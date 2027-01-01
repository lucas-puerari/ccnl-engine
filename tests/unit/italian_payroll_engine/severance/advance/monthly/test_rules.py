"""The quota of the month paid with the pay: who may have it and what it stops."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.severance.advance.monthly.rules import (
    check_month_quota,
    month_quota_clause,
    pays_month_quota,
)
from italian_payroll_engine.severance.advance.services import pay_tfr
from tests.integration.italian_payroll_engine.severance.advance.test_services import (
    _event,
    _request,
)

_QUOTA = TfrAdvanceEvent(date(2026, 1, 20))
_SEASONAL = FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL)
_FARM: dict[str, Any] = {
    "ccnl_id": "operai-agricoli-florovivaisti",
    "level_code": "Area2",
    "contributable_hours": None,
    "weekly_hours": None,
    "tfr_fund": None,
    "employment_period": EmploymentPeriod(date(2026, 1, 1)),
}


def _context(contract: object, *events: TfrAdvanceEvent, **fields: Any) -> Any:  # noqa: ANN401
    request = _request(1, *events, contract_type=contract, **{**_FARM, **fields})
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("events", "pays"),
    [((), False), ((_event(1, "10"),), False), ((_event(1, "10"), _QUOTA), True)],
)
def test_an_event_without_an_amount_is_the_quota(
    events: tuple[object, ...], pays: bool
) -> None:
    """An advance of a stated amount leaves the quota where it goes."""
    assert pays_month_quota(events) is pays


def test_the_clause_and_the_season() -> None:
    """A seasonal fixed term has no notice, another one has."""
    assert month_quota_clause(_context(_SEASONAL)) is not None
    assert check_month_quota(_context(_SEASONAL)) == ()
    (notice,) = check_month_quota(_context(FixedTerm()))

    assert notice.code == "tfr_monthly_seasonal_only"
    assert notice.capability == "termination_tfr"
    assert notice.status is CalculationStatus.PROVISIONAL
    assert "FixedTerm.naspi_exclusion" in notice.message
    assert not notice.blocks


@pytest.mark.parametrize("contract", [Permanent(), Apprentice(months_elapsed=1)])
def test_no_other_contract_has_it(contract: object) -> None:
    """The clause is of the fixed-term workers."""
    with pytest.raises(InvalidInputError, match="state the amount") as raised:
        check_month_quota(_context(contract))
    assert raised.value.field == "TfrAdvanceEvent.amount"
    assert raised.value.feature == "termination_tfr"


@pytest.mark.parametrize("without", ["rules", "clause"])
def test_no_clause_no_monthly_tfr(without: str) -> None:
    """A CCNL without work rules, or whose rules are silent."""
    ctx = _context(_SEASONAL)
    rules = ctx.contract.ccnl.work_rules
    silent = (
        None if without == "rules" else rules.model_copy(update={"monthly_tfr": None})
    )
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": silent})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))

    assert month_quota_clause(ctx) is None
    with pytest.raises(InvalidInputError, match=r"work_rules\.monthly_tfr"):
        check_month_quota(ctx)


@pytest.mark.parametrize(
    ("quota", "paid"), [("80.00", ["80.00"]), ("0.01", ["0.01"]), ("0", []), ("-5", [])]
)
def test_the_quota_of_the_run_is_paid(quota: str, paid: list[str]) -> None:
    """The whole quota, with no revaluation in it; nothing without one."""
    effect = pay_tfr(
        _context(_SEASONAL, _QUOTA), Decimal(quota), run_to_pension_fund=False
    )

    assert [str(i.amount) for i in effect.items] == paid
    assert [a.taxable for a in effect.advances] == [Decimal(p) for p in paid]
    if paid:
        clause = effect.decisions[0]
        assert clause.rule == "operai-agricoli-florovivaisti:work_rules.monthly_tfr"
        assert clause.source is not None
        assert clause.source.page == "35"


def test_the_seasonal_notice_says_who_may_have_the_quota() -> None:
    """The whole text of the notice of a fixed term not stated seasonal."""
    (notice,) = check_month_quota(_context(FixedTerm()))

    assert notice.message == (
        "the TFR of the month is paid with the pay: the CCNL allows it for a "
        "seasonal activity, which FixedTerm.naspi_exclusion does not state; the "
        "TFR of any other worker is accrued"
    )


def test_the_refusal_says_what_the_quota_needs() -> None:
    """The whole text of the refusal of a permanent worker."""
    with pytest.raises(InvalidInputError) as raised:
        check_month_quota(_context(Permanent()))

    assert str(raised.value) == (
        "a TfrAdvanceEvent without an amount pays the TFR of the month, which "
        "needs a clause of the CCNL (work_rules.monthly_tfr) and a fixed-term "
        "worker: state the amount of the advance"
    )
