"""Direct Sunday-ending week counts and weekly permit assignment."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import (
    _week_worked,
    _weekly_permit,
    accrue_month,
    worked_weeks,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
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


def test_the_split_week_is_not_counted_again_after_exit() -> None:
    """An exit on Saturday February 28 assigns that week to February only."""
    saturday = (Decimal(0),) * 5 + (Decimal(8), Decimal(0))
    day = date(2026, 2, 28)
    period = EmploymentPeriod(day, ended_on=day)
    assert worked_weeks(2026, 2, period, frozenset(), saturday, close_on_exit=True) == 1
    assert worked_weeks(2026, 3, period, frozenset(), saturday, close_on_exit=True) == 0
    assert (
        worked_weeks(2026, 2, period, frozenset({day}), saturday, close_on_exit=True)
        == 0
    )


@pytest.mark.parametrize(
    ("month", "hire", "exit_day", "close", "expected"),
    [
        (3, date(2025, 1, 1), None, True, 5),
        (5, date(2025, 1, 1), None, False, 5),
        (3, date(2025, 1, 1), date(2026, 3, 15), True, 3),
        (3, date(2025, 1, 1), date(2026, 3, 31), True, 6),
        (3, date(2025, 1, 1), date(2026, 3, 31), False, 5),
        (3, date(2025, 1, 1), date(2026, 4, 10), True, 5),
        (3, date(2025, 1, 1), date(2026, 3, 1), True, 1),
        (3, date(2025, 1, 1), date(2026, 3, 2), True, 2),
    ],
    ids=[
        "no-exit",
        "month-ending-on-sunday",
        "exit-on-sunday",
        "exit-in-open-week",
        "open-week-not-closed",
        "exit-next-month",
        "exit-on-the-first",
        "exit-on-first-monday",
    ],
)
def test_the_exit_closes_the_last_week_in_its_own_month(
    month: int,
    hire: date,
    exit_day: date | None,
    *,
    close: bool,
    expected: int,
) -> None:
    """Leaving on Tuesday 31 March earns that week in March."""
    period = EmploymentPeriod(hire, ended_on=exit_day)
    assert (
        worked_weeks(2026, month, period, frozenset(), _HOURS, close_on_exit=close)
        == expected
    )


def test_a_sunday_shift_counts_only_when_asked() -> None:
    """The default week runs from Monday to Saturday."""
    sunday = (Decimal(0),) * 6 + (Decimal(8),)
    assert worked_weeks(2026, 4, None, frozenset(), sunday) == 0


_MONDAY_2 = date(2026, 3, 2)
_SATURDAY_7 = date(2026, 3, 7)


@pytest.mark.parametrize(
    ("period", "absent", "worked"),
    [
        (None, frozenset(), True),
        (EmploymentPeriod(date(2026, 3, 6)), frozenset(), True),
        (EmploymentPeriod(date(2026, 3, 7)), frozenset(), False),
        (EmploymentPeriod(date(2025, 1, 1), ended_on=_MONDAY_2), frozenset(), True),
        (
            EmploymentPeriod(date(2025, 1, 1), ended_on=date(2026, 3, 1)),
            frozenset(),
            False,
        ),
        (None, frozenset(date(2026, 3, d) for d in range(2, 7)), False),
        (None, frozenset(date(2026, 3, d) for d in range(2, 6)), True),
    ],
    ids=[
        "whole-week",
        "hired-friday",
        "hired-saturday",
        "left-monday",
        "left-before",
        "all-absent",
        "friday-worked",
    ],
)
def test_a_week_is_worked_by_one_scheduled_day_under_contract(
    period: EmploymentPeriod | None, absent: frozenset[date], *, worked: bool
) -> None:
    """Monday 2 to Saturday 7 March, working Monday to Friday."""
    assert _week_worked(_MONDAY_2, _SATURDAY_7, period, absent, _HOURS) is worked


def test_a_day_of_one_hour_is_a_worked_day() -> None:
    """Any scheduled time makes the week worked."""
    hour = (Decimal(1),) * 7
    assert _week_worked(_MONDAY_2, _MONDAY_2, None, frozenset(), hour)


@pytest.mark.parametrize(
    ("before", "after"),
    [((), (date(2026, 3, 30),)), ((date(2026, 2, 27),), ())],
    ids=["recorded", "cleared"],
)
def test_the_account_keeps_only_the_dates_of_the_latest_month(
    before: tuple[date, ...], after: tuple[date, ...]
) -> None:
    """The next run reads the absences of the week still open."""
    facts = AccrualFacts(
        year=2026,
        month=3,
        service=MonthService(served=31, days=31),
        headcount=20,
        hired_on=None,
        seniority_months=None,
        weekly_absent_days=after,
    )
    account = accrue_month(
        LeaveAccount(weekly_absent_days=before),
        LeaveRules(default_annual_days=Decimal(20)),
        facts,
    )
    assert account.weekly_absent_days == after


def test_the_week_can_include_an_explicitly_scheduled_sunday() -> None:
    """The worked-week rule can count Sunday itself when scheduled."""
    sunday = (Decimal(0),) * 6 + (Decimal(8),)
    assert worked_weeks(2026, 4, None, frozenset(), sunday, include_sunday=True) == 4


def _permit(weekly: WorkedWeekHours | None) -> PermitRules:
    """Provide only the weekly clause the helper reads.

    Returns:
        A typed stub of the permit clause.
    """
    return cast("PermitRules", SimpleNamespace(worked_week_hours=weekly))


def _facts(roles: frozenset[str] | None, ratio: Decimal | None = None) -> AccrualFacts:
    """Provide the certified weeks and assignment.

    Returns:
        A typed stub of the accrual facts.
    """
    return cast(
        "AccrualFacts",
        SimpleNamespace(roles=roles, worked_weeks=2, part_time_ratio=ratio),
    )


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
    assert _weekly_permit(
        _permit(weekly.model_copy(update={"prorate": True})),
        _facts(frozenset({"desk"}), Decimal("0.5")),
    ) == (
        Decimal(18),
        True,
    )
