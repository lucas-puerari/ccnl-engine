"""Direct Sunday-ending week counts and weekly permit assignment."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.models import AccrualFacts
from italian_payroll_engine.leave.accrual.rules import _weekly_permit, worked_weeks
from italian_payroll_engine.leave.permit.models import PermitRules, WorkedWeekHours

_HOURS = (Decimal(8),) * 5 + (Decimal(0), Decimal(0))


@pytest.mark.parametrize(
    ("hire", "exit_day", "absent", "expected"),
    [
        (None, None, frozenset(), 5),
        (date(2026, 3, 1), None, frozenset(), 4),
        (date(2026, 3, 2), date(2026, 3, 2), frozenset(), 1),
        (date(2026, 3, 2), None, frozenset(date(2026, 3, d) for d in range(2, 7)), 3),
        (date(2026, 3, 2), date(2026, 3, 2), frozenset({date(2026, 3, 3)}), 1),
    ],
)
def test_weeks_ending_in_march(
    hire: date | None, exit_day: date | None, absent: frozenset[date], expected: int
) -> None:
    """The first week starts in February; one worked Monday suffices."""
    period = None if hire is None else EmploymentPeriod(hire, ended_on=exit_day)
    assert worked_weeks(2026, 3, period, absent, _HOURS) == expected


def test_first_week_starts_before_month() -> None:
    """February 28 belongs to the Sunday ending on March 1."""
    saturday = (Decimal(0),) * 5 + (Decimal(8), Decimal(0))
    assert (
        worked_weeks(
            2026,
            3,
            EmploymentPeriod(date(2026, 2, 28), ended_on=date(2026, 2, 28)),
            frozenset(),
            saturday,
        )
        == 1
    )


def _permit(weekly: WorkedWeekHours | None) -> PermitRules:
    """Provide only the weekly clause the helper reads.

    Returns:
        A typed stub of the permit clause.
    """
    return cast("PermitRules", SimpleNamespace(worked_week_hours=weekly))


def _facts(roles: frozenset[str] | None) -> AccrualFacts:
    """Provide the certified weeks and assignment.

    Returns:
        A typed stub of the accrual facts.
    """
    return cast("AccrualFacts", SimpleNamespace(roles=roles, worked_weeks=2))


def test_weekly_credit_assignment_and_unknown_role() -> None:
    """Two weeks give 36 twelfths; missing assignment marks the result uncertain."""
    weekly = WorkedWeekHours(role="desk", hours=Decimal("1.5"))
    assert _weekly_permit(_permit(None), _facts(None)) == (Decimal(0), True)
    assert _weekly_permit(_permit(weekly), _facts(None)) == (Decimal(0), False)
    assert _weekly_permit(_permit(weekly), _facts(frozenset())) == (Decimal(0), True)
    assert _weekly_permit(_permit(weekly), _facts(frozenset({"desk"}))) == (
        Decimal(36),
        True,
    )
