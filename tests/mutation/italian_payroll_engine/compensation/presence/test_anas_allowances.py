"""Hand oracle for the 1997 ANAS protocol, point 3."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.presence.rules import add_daily_presence
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("anas")
_DAY = date(2026, 4, 27)
_RISK = frozenset({"risk_duty"})


@pytest.mark.parametrize(
    ("count", "expected"), [(8, "9.92"), (0, "0.00"), (None, None)]
)
def test_eligible_days(count: int | None, expected: str | None) -> None:
    """Six work days and two qualifying absences pay eight rates, not six."""
    chain = add_daily_presence(
        MonthlyPayChain(base=Decimal(0), seniority=Decimal(0), allowances=()),
        load_ccnl("anas").parameters.daily_presence_allowances,
        _DAY,
        _RISK,
        6,
        4,
        eligible_days=count,
    )
    assert tuple(amount for _, amount in chain.allowances) == (
        () if expected is None else (Decimal(expected),)
    )


def test_invalid_count() -> None:
    """The public fact rejects a count above even the longest month."""
    with pytest.raises(InvalidInputError, match="allowance_eligible_days"):
        PeriodFacts(allowance_eligible_days=32)


@pytest.mark.parametrize(
    ("roles", "days", "expected"),
    [
        (_RISK, 8, {"RISK_ALLOWANCE": Decimal("9.92")}),
        (frozenset({"cash_handling"}), None, {"CASH_HANDLING": Decimal("20.14")}),
        (frozenset(), None, {}),
        (_RISK, None, {}),
    ],
    ids=["risk", "cash", "neither", "unknown-count"],
)
def test_protocol_pay(
    roles: frozenset[str], days: int | None, expected: dict[str, Decimal]
) -> None:
    """Continuing duties only; cash handling is whole at half time."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=4),
            payment_date=_DAY,
            ccnl_id="anas",
            level_code="B1",
            opening_state=PeriodState.zero(),
            roles=roles,
            allowance_eligible_days=days,
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = {getattr(i, "allowance_code", None): i.amount for i in result.pay_items}
    assert {
        k: v for k, v in items.items() if k in {"RISK_ALLOWANCE", "CASH_HANDLING"}
    } == expected
    assert any(issue.fact == "allowance_eligible_days" for issue in result.issues) == (
        roles == _RISK and days is None
    )
