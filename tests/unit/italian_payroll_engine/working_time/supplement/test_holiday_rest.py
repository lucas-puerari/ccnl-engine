"""An expired holiday rest is a separate declaration, not work this month."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import resolve_work_event

_DUE = date(2026, 8, 6)


def test_rest_pays_only_the_principal_at_the_settlement_quota() -> None:
    """Four hours at 1560/156 cost 40, not the fixed allowance or a multiplier."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    allowance = ccnl.levels[0].fixed_allowances[0]
    chain = MonthlyPayChain(
        Decimal(1560), Decimal(0), ((allowance, Decimal("103.29")),)
    )
    terms = HourlyTerms(ccnl=ccnl, chain=chain)
    event = HolidayWorkEvent(_DUE, unrested_hours=Decimal(4))
    result = resolve_work_event(event, CCNLOvertimeBands(), terms)
    assert result.event == HolidayWorkEvent(
        _DUE, supplement_amount=Decimal("40.00"), hours=Decimal(4)
    )
    assert result.apart == 0
    assert result.ordinary_tax
    (decision,) = result.decisions
    assert decision.amount == Decimal("40.00")
    assert decision.source is not None
    assert decision.source.section == "Art. 31"


@pytest.mark.parametrize("slug", [None, "commercio-confcommercio"])
def test_settlement_without_a_clause_is_not_silently_paid(slug: str | None) -> None:
    """Neither no contract nor an unrelated one models this input."""
    ccnl = None if slug is None else load_ccnl(slug)
    event = HolidayWorkEvent(_DUE, unrested_hours=Decimal(1))
    with pytest.raises(MissingRuleError, match="no holiday rest settlement"):
        resolve_work_event(event, CCNLOvertimeBands(), HourlyTerms(ccnl=ccnl))


@pytest.mark.parametrize(
    "kwargs", [{"hours": Decimal(1)}, {"supplement_amount": Decimal(0)}, {"shifts": 1}]
)
def test_the_work_and_settlement_are_not_declared_in_one_event(
    kwargs: dict[str, object],
) -> None:
    """Do not accept a second premium input for the settlement."""
    with pytest.raises(InvalidInputError, match="separate settlement event"):
        HolidayWorkEvent(_DUE, unrested_hours=Decimal(1), **kwargs)  # type: ignore[arg-type]


@pytest.mark.parametrize("hours", [Decimal(0), Decimal(-1), Decimal(745)])
def test_settlement_hours_are_positive_and_bounded(hours: Decimal) -> None:
    """An omitted fact is not the same as explicit zero or invalid hours."""
    with pytest.raises(InvalidInputError, match=r"HolidayWorkEvent\.unrested_hours"):
        HolidayWorkEvent(_DUE, unrested_hours=hours)
