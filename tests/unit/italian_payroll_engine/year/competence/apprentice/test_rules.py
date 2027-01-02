"""Apprenticeship month counts in a competence-year run."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.year.competence.apprentice.rules import (
    employment_on,
    plan_apprentice,
)
from tests.unit.italian_payroll_engine.builders import year_plan


@pytest.mark.parametrize(
    ("hired", "contract", "month", "expected"),
    [
        # A mid-month hire completes its first month after February starts.
        (date(2026, 1, 16), Apprentice(0), 2, 0),
        # With no hire, the opening balance is dated the first of January.
        (None, Apprentice(0), 2, 1),
        # A previous-year hire does not date this year's opening balance.
        (date(2025, 1, 1), Apprentice(4), 2, 5),
        # A first-day hire sets the anniversary even for a mid-month balance.
        (date(2025, 1, 1), Apprentice(3, months_as_of=date(2026, 1, 16)), 2, 4),
    ],
    ids=["mid-month-hire", "unknown-hire", "previous-year-hire", "dated-balance"],
)
def test_plan_counts_completed_months(
    hired: date | None, contract: Apprentice, month: int, expected: int
) -> None:
    """The opening date and hire anniversary determine the completed months."""
    plan = year_plan(
        2026,
        "cooperative-sociali",
        "C2",
        contract_type=contract,
        employment_period=None if hired is None else EmploymentPeriod(hired),
    )
    result = plan_apprentice(plan.employment, 2026, PayrollRun.regular(2026, month))
    assert isinstance(result.contract_type, Apprentice)
    assert result.contract_type.months_elapsed == expected
    assert result.contract_type.months_as_of is None


@pytest.mark.parametrize(
    ("until", "level"),
    [
        (None, "D1"),
        (date(2026, 11, 30), "C2"),
        (date(2026, 12, 1), "D1"),
        (date(2027, 1, 31), "D1"),
    ],
)
def test_an_extra_month_takes_no_change_after_the_month_of_its_pay(
    until: date | None, level: str
) -> None:
    """The level from 1 December is not in a thirteenth that is the November pay."""
    first = year_plan(2026, "cooperative-sociali", "C2").employment
    later = year_plan(2026, "cooperative-sociali", "D1").employment
    timeline = ((date.min, first), (date(2026, 12, 1), later))
    run, paid = PayrollRun.thirteenth(2026, 12), date(2026, 12, 18)

    assert employment_on(timeline, run, paid, 2026, until).level_code == level
