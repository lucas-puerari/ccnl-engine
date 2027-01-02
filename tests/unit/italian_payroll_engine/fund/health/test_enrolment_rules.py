"""The quota una tantum a fund charges at the enrolment, in the month of hiring."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.fund.health.enrolment.models import EnrolmentFee
from italian_payroll_engine.fund.health.enrolment.rules import (
    enrolment_fee,
    first_enrolment_notice,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2026, 6, 10)


def _series(value: str, since: str = "2018-01-01") -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [{"valid_from": since, "valid_until": None, "value": value}]
    })


_FEE = EnrolmentFee(employer=_series("15"), part_time=_series("8"))


def _ctx(
    *,
    hired: date | None = _HIRED,
    competence: date = date(2026, 6, 1),
    kind: RunKind = RunKind.REGULAR,
    weekly: str | None = None,
    joined: frozenset[str] | None = None,
    paid: frozenset[str] | None = None,
    firm: dict[str, date] | None = None,
    pays: frozenset[str] | None = frozenset(),
) -> RunContext:
    period = None if hired is None else SimpleNamespace(started_on=hired)
    hours = None if weekly is None else WeeklyHours(Decimal(weekly))
    request = SimpleNamespace(
        employment_period=period,
        weekly_hours=hours,
        funds_joined_before=joined,
        funds_paid_this_year=paid,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employer=SimpleNamespace(funds_joined_on=firm or {}, contractual_funds=pays),
    )
    contract = SimpleNamespace(tctx=SimpleNamespace(competence=competence))
    return SimpleNamespace(request=request, contract=contract, run_kind=kind)  # type: ignore[return-value]


def _fund(
    fee: EnrolmentFee | None = _FEE,
    code: str = "quas",
    *,
    choice: bool = False,
    default: bool = False,
) -> ContractualFund:
    return SimpleNamespace(  # type: ignore[return-value]
        enrolment_fee=fee,
        code=code,
        alternative=object() if choice else None,
        alternative_in=None,
        group=None,
        default_paid=default,
    )


@pytest.mark.parametrize(
    ("ctx", "fee"),
    [
        (_ctx(), Decimal(15)),
        (_ctx(weekly="20"), Decimal(8)),
        (_ctx(weekly="40"), Decimal(15)),
        (_ctx(competence=date(2026, 7, 1)), Decimal(0)),
        (_ctx(competence=date(2025, 6, 1)), Decimal(0)),
        (_ctx(kind=RunKind.THIRTEENTH), Decimal(0)),
        (_ctx(kind=RunKind.FOURTEENTH), Decimal(0)),
        (_ctx(hired=None), Decimal(0)),
    ],
    ids=[
        "hire-month",
        "part-time",
        "full-time-stated",
        "next-month",
        "same-month-other-year",
        "thirteenth",
        "fourteenth",
        "unknown-hire",
    ],
)
def test_the_fee_of_the_month_of_hiring(ctx: RunContext, fee: Decimal) -> None:
    """Charged once, in a run of the month of hiring, the part-time fee apart."""
    assert enrolment_fee(_fund(), ctx) == fee


def test_no_fee_without_a_clause() -> None:
    """A fund with no enrolment fee charges nothing."""
    assert enrolment_fee(_fund(None), _ctx()) == 0


def test_a_part_timer_pays_the_fee_of_all_when_none_is_set() -> None:
    """No part-time fee: the part-timer is charged the general one."""
    fee = EnrolmentFee(employer=_series("285.90"))
    assert enrolment_fee(_fund(fee), _ctx(weekly="20")) == Decimal("285.90")


def test_no_fee_before_the_clause() -> None:
    """Hired before the fee applied: nothing."""
    fee = EnrolmentFee(employer=_series("340", since="2027-01-01"))
    assert enrolment_fee(_fund(fee), _ctx()) == 0


_FIRST = EnrolmentFee(employer=_series("340"), first_only=True)


@pytest.mark.parametrize(
    ("fee", "joined", "due"),
    [
        (_FIRST, None, "340"),
        (_FIRST, frozenset(), "340"),
        (_FIRST, frozenset({"est"}), "340"),
        (_FIRST, frozenset({"quas"}), "0"),
        (_FEE, frozenset({"quas"}), "15"),
    ],
)
def test_a_first_enrolment_fee_is_owed_once_in_a_life(
    fee: EnrolmentFee, joined: frozenset[str] | None, due: str
) -> None:
    """A worker an earlier employer enrolled owes none, if the fee says so."""
    assert enrolment_fee(_fund(fee), _ctx(joined=joined)) == Decimal(due)


def test_the_year_paid_by_an_earlier_employer_is_an_enrolment() -> None:
    """Who paid the year enrolled the worker: no fee, whatever else is stated."""
    paid, other = frozenset({"quas"}), frozenset({"est"})

    assert enrolment_fee(_fund(_FIRST), _ctx(paid=paid)) == 0
    assert enrolment_fee(_fund(_FIRST), _ctx(joined=other, paid=paid)) == 0
    assert enrolment_fee(_fund(_FIRST), _ctx(joined=paid, paid=other)) == 0
    assert enrolment_fee(_fund(_FIRST), _ctx(paid=other)) == 340
    assert enrolment_fee(_fund(_FEE), _ctx(paid=paid)) == 0
    assert enrolment_fee(_fund(_FEE), _ctx(paid=other)) == 15


def test_the_unstated_enrolment_has_a_notice() -> None:
    """It names the funds that charge the fee, and does not stop the run."""
    funds = (_fund(_FIRST), _fund(_FIRST, "cadiprof"), _fund(_FEE, "est"), _fund(None))
    (notice,) = first_enrolment_notice(funds, _ctx())
    assert notice.code == "fund_first_enrolment_unknown"
    assert notice.message == (
        "a fund charges the employer a fee, quas (340.00 EUR), cadiprof "
        "(340.00 EUR), at the first enrolment of the worker only: charged as "
        "if this were the first; state Employment.funds_joined_before"
    )
    assert notice.cause is IssueCause.FACT
    assert notice.status is CalculationStatus.PROVISIONAL
    assert (notice.fact, notice.capability) == (
        "funds_joined_before",
        "contractual_funds",
    )
    assert not notice.blocks


@pytest.mark.parametrize(
    ("fee", "ctx"),
    [
        (_FIRST, _ctx(joined=frozenset())),
        (_FIRST, _ctx(competence=date(2026, 7, 1))),
        (_FEE, _ctx()),
        (None, _ctx()),
    ],
    ids=["stated", "no-fee-in-the-month", "fee-of-every-hiring", "no-fee"],
)
def test_no_notice_when_nothing_is_guessed(
    fee: EnrolmentFee | None, ctx: RunContext
) -> None:
    """Only a fee charged on an unstated fact is told."""
    assert first_enrolment_notice((_fund(fee),), ctx) == ()


_JOINING = EnrolmentFee(
    employer=_series("30", since="2026-06-15"), first_only=True, firm_joining=True
)


@pytest.mark.parametrize(
    ("firm", "competence", "joined", "due"),
    [
        (date(2026, 6, 20), date(2026, 6, 1), None, "30"),
        (date(2026, 6, 14), date(2026, 6, 1), None, "0"),
        (date(2026, 7, 2), date(2026, 7, 1), None, "30"),
        (date(2026, 7, 2), date(2026, 6, 1), None, "0"),
        (date(2025, 6, 20), date(2026, 6, 1), None, "0"),
        (date(2026, 6, 20), date(2026, 6, 1), frozenset({"quas"}), "0"),
        (None, date(2026, 6, 1), None, "0"),
    ],
    ids=["joins", "before-the-fee", "later", "not-yet", "year", "enrolled", "unstated"],
)
def test_a_joining_fee_is_owed_in_the_month_of_the_firm(
    firm: date | None, competence: date, joined: frozenset[str] | None, due: str
) -> None:
    """The month of the firm, whatever that of the hiring (10 June)."""
    days = {} if firm is None else {"quas": firm}
    ctx = _ctx(competence=competence, joined=joined, firm=days)
    assert enrolment_fee(_fund(_JOINING), ctx) == Decimal(due)


def test_a_joining_fee_needs_no_day_of_hiring() -> None:
    """The staff in force owes it, a worker of unknown hiring too."""
    ctx = _ctx(hired=None, firm={"quas": date(2026, 6, 20)})
    assert enrolment_fee(_fund(_JOINING), ctx) == 30


def test_the_unstated_joining_has_a_notice() -> None:
    """In the month of hiring, with the amount not charged."""
    fee = EnrolmentFee(employer=_series("30"), firm_joining=True)
    ctx = _ctx(firm={"other": _HIRED})
    (notice,) = first_enrolment_notice((_fund(fee, "est"),), ctx)
    assert notice.code == "fund_firm_joining_unknown"
    assert notice.message == (
        "a fund charges the employer a fee, est (30.00 EUR), when the firm first "
        "joins, for its staff of that month: not charged, as if the firm had "
        "joined before; state EmployerProfile.funds_joined_on"
    )
    assert (notice.fact, notice.blocks) == ("funds_joined_on", False)


def test_both_notices_have_their_own_funds() -> None:
    """A stated firm with an unstated worker is a first-enrolment notice."""
    joining = EnrolmentFee(employer=_series("30"), first_only=True, firm_joining=True)
    ctx = _ctx(firm={"stated": _HIRED})
    funds = (_fund(None), _fund(joining, "open"), _fund(joining, "stated"))
    worker, firm = first_enrolment_notice(funds, ctx)
    assert "a fee, stated (30.00 EUR), at the first" in worker.message
    assert "a fee, open (30.00 EUR), when the firm" in firm.message


@pytest.mark.parametrize(
    ("pays", "told"),
    [(None, 0), (frozenset(), 0), (frozenset({"quas"}), 1)],
)
def test_a_fund_the_employer_does_not_pay_is_not_told(
    pays: frozenset[str] | None, told: int
) -> None:
    """A fund with an element in its place charges a fee only when paid."""
    funds = (_fund(_FIRST, "unpaid", choice=True), _fund(_FIRST, choice=True))
    notices = first_enrolment_notice(funds, _ctx(pays=pays))
    assert len(notices) == told
    assert all("a fee, quas (340.00 EUR), at" in n.message for n in notices)


@pytest.mark.parametrize(
    ("pays", "told"),
    [(None, 1), (frozenset(), 0), (frozenset({"quas"}), 1)],
    ids=["unstated", "none", "named"],
)
def test_a_fund_paid_by_default_charges_its_fee_when_nothing_is_stated(
    pays: frozenset[str] | None, told: int
) -> None:
    """With an element in its place, it is unpaid only for who leaves it out."""
    fund = _fund(_FIRST, choice=True, default=True)
    assert len(first_enrolment_notice((fund,), _ctx(pays=pays))) == told
