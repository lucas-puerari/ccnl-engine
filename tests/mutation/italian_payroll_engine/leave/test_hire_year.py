"""Direct cases for calendar-year ferie accrual exceptions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.accrual.ferie.hire.rules import hire_year_credit
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.models import HireYearLeave, LeaveRules


@pytest.mark.parametrize(
    ("hire", "month", "role", "served", "expected"),
    [
        (None, 3, None, 1, (26, 0, False)),
        (date(2025, 12, 31), 3, "direct", 1, (26, 0, False)),
        (date(2026, 3, 31), 3, None, 1, (26, 0, False)),
        (date(2026, 3, 31), 3, "direct", 1, (24, 1, True)),
        (date(2026, 3, 31), 3, "direct", 0, (24, 0, False)),
        (date(2026, 1, 1), 11, "direct", 30, (0, 0, False)),
        (date(2026, 3, 31), 3, "disabled", 1, (24, 1, True)),
        (date(2026, 12, 31), 12, "disabled", 1, (144, 1, True)),
        (date(2026, 12, 31), 12, "area", 1, (20, 1, True)),
    ],
)
def test_hire_year_changes_only_a_qualifying_hire(
    hire: date | None,
    month: int,
    role: str | None,
    served: int,
    expected: tuple[int, int, bool],
) -> None:
    """The rate, credited hiring fraction and cap follow the stated terms."""
    direct = role in {"direct", "disabled"}
    roles = frozenset(
        {"direct", "disabled_law_68"} if role == "disabled" else {"direct"}
    )
    rule = (
        HireYearLeave(annual_days=Decimal(20))
        if role == "area"
        else HireYearLeave(annual_days=Decimal(24), cap_days=Decimal(20), role="direct")
    )
    rules = LeaveRules(
        default_annual_days=Decimal(26),
        hire_year=rule,
        first_year_disabled_minimum=(Decimal(20), Decimal(12)),
    )
    facts = AccrualFacts(
        year=2026,
        month=month,
        headcount=1,
        hired_on=hire,
        roles=roles if direct else None,
        service=MonthService(served=served, days=31, known=True),
    )
    days, credit, exact = expected
    assert hire_year_credit(rules, facts, Decimal(26), Decimal(0), False) == (
        Decimal(days),
        Decimal(credit),
        exact,
    )


def test_uncapped_disability_minimum_is_not_a_replacement() -> None:
    """An uncapped rule retains the higher ordinary rate."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        first_year_disabled_minimum=(Decimal(12), Decimal(6)),
    )
    facts = AccrualFacts(
        year=2026,
        month=2,
        headcount=1,
        hired_on=date(2026, 1, 31),
        roles=frozenset({"disabled_law_68"}),
        service=MonthService(served=28, days=28, known=True),
    )
    assert hire_year_credit(rules, facts, Decimal(20), Decimal(1), True) == (
        Decimal(20),
        Decimal(1),
        True,
    )
