"""A month of hiring wholly in an unpaid leave: the fee stays, the shares stop."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.enrolment.models import EnrolmentFee
from italian_payroll_engine.fund.health.models import FundAmount
from italian_payroll_engine.fund.health.suspension.rules import suspend
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2026, 3, 2)
_CODES = frozenset({"fontur_terme"})


def _series(value: str) -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": value}]
    })


def _fund(**update: object) -> ContractualFund:
    funds = load_ccnl("aziende-termali-federterme").parameters.health_funds
    fund = next(f for f in funds if f.code == "fontur_terme")
    share = FundAmount(monthly=_series("5"))
    reduced = {"reduced_employer": share, "reduced_employee": share}
    return fund.model_copy(update={**reduced, **update})


def _ctx(
    *,
    pays: frozenset[str] | None = _CODES,
    month: int = 3,
    joined: frozenset[str] | None = frozenset(),
) -> RunContext:
    return SimpleNamespace(  # type: ignore[return-value]
        run_kind=RunKind.REGULAR,
        contract=SimpleNamespace(
            tctx=SimpleNamespace(competence=date(2026, month, 1)),
        ),
        request=SimpleNamespace(
            employment_period=SimpleNamespace(started_on=_HIRED),
            employer=SimpleNamespace(contractual_funds=pays, funds_joined_on={}),
            funds_joined_before=joined,
            funds_paid_this_year=None,
            weekly_hours=None,
            full_time_weekly_hours=None,
        ),
    )


def test_the_fee_is_left_alone() -> None:
    """Every share and the element are cleared, the fee is not."""
    fund = _fund()
    (kept,), (notice,) = suspend(_ctx(), (fund,), unpaid_leave=True)

    assert (kept.code, kept.enrolment_fee) == (fund.code, fund.enrolment_fee)
    share = kept.employer
    assert share is not None
    assert share.monthly is not None
    assert share.monthly.value_at(_HIRED) == 0
    assert share.annual is None
    assert share.rate is None
    assert kept.employee is None
    assert kept.reduced_employer is None
    assert kept.reduced_employee is None
    assert kept.alternative is None
    assert notice.code == "contractual_fund_suspended_in_unpaid_leave"


@pytest.mark.parametrize(
    ("ctx", "update"),
    [
        (_ctx(pays=frozenset()), {}),
        (_ctx(pays=None), {}),
        (_ctx(month=4), {}),
        (_ctx(joined=_CODES), {}),
        (_ctx(), {"enrolment_fee": None}),
    ],
    ids=["not-paid", "unstated", "month-after", "enrolled-before", "no-fee"],
)
def test_a_fund_without_a_fee_due_is_dropped(
    ctx: RunContext, update: dict[str, object]
) -> None:
    """Nothing is owed: the notice of the suspension alone."""
    kept, notices = suspend(ctx, (_fund(**update),), unpaid_leave=True)

    assert kept == ()
    assert len(notices) == 1


def test_a_fund_with_nothing_in_its_place_keeps_its_fee() -> None:
    """The employer owes it whatever it states."""
    fund = _fund(alternative=None)
    kept, _ = suspend(_ctx(pays=None), (fund,), unpaid_leave=True)

    assert [f.code for f in kept] == ["fontur_terme"]


def test_the_fee_not_charged_is_told() -> None:
    """A joining fee of an unstated firm has its notice in the leave."""
    fee = EnrolmentFee(employer=_series("30"), firm_joining=True)
    kept, notices = suspend(_ctx(), (_fund(enrolment_fee=fee),), unpaid_leave=True)

    assert kept == ()
    assert [n.code for n in notices] == [
        "contractual_fund_suspended_in_unpaid_leave",
        "fund_firm_joining_unknown",
    ]


def test_without_a_leave_nothing_changes() -> None:
    """The funds as given, and no notice."""
    fund = _fund()
    assert suspend(_ctx(), (fund,), unpaid_leave=False) == ((fund,), ())
