"""The days of a parental leave by the hour: their checks."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.errors import InvalidInputError

_BORN = date(2025, 6, 1)
_TAKEN = ParentalLeaveTaken(0, 0, 0)


def _hours(*days: int, hours: str = "4") -> tuple[LeaveHours, ...]:
    return tuple(LeaveHours(date(2026, 3, d), Decimal(hours)) for d in days)


def test_the_leave_is_dated_and_cut_to_the_month() -> None:
    """The first day dates it; a run takes its days and hours."""
    leave = HourlyParentalLeaveEvent(_hours(30, 31), _BORN, _TAKEN, Decimal(8))

    assert leave.event_date == date(2026, 3, 30)
    assert leave.within(date(2026, 3, 31), date(2026, 4, 30)) == (
        date(2026, 3, 31),
        date(2026, 3, 31),
    )
    assert leave.within(date(2026, 4, 1), date(2026, 4, 30)) is None
    assert leave.hours_within(date(2026, 3, 1), date(2026, 3, 31)) == Decimal(8)
    empty = leave.hours_within(date(2026, 4, 1), date(2026, 4, 30))
    assert (empty, type(empty)) == (Decimal(0), Decimal)


@pytest.mark.parametrize(
    ("hours", "average", "born", "match"),
    [
        ((), Decimal(8), _BORN, "non-empty tuple"),
        (_hours(3, 2), Decimal(8), _BORN, "in order"),
        (_hours(2, 3), Decimal(8), date(2026, 3, 3), "precede child_born_on"),
    ],
)
def test_wrong_days_are_rejected(
    hours: tuple[LeaveHours, ...], average: Decimal, born: date, match: str
) -> None:
    """Days in order, from the birth on."""
    with pytest.raises(InvalidInputError, match=match) as error:
        HourlyParentalLeaveEvent(hours, born, _TAKEN, average)

    assert (error.value.field, error.value.feature) == (
        "HourlyParentalLeaveEvent.hours",
        "parental_leave",
    )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"average_daily_hours": Decimal(0)}, "average_daily_hours"),
        ({"average_daily_hours": 8}, "average_daily_hours"),
        ({"average_daily_hours": Decimal("24.01")}, "average_daily_hours"),
        ({"hours": (date(2026, 3, 2),)}, "hours"),
        ({"individual_income": Decimal("-0.01")}, "individual_income"),
        ({"topped_up_days_before": Decimal("-0.5")}, "topped_up_days_before"),
        ({"protection_ended_on": "2025-09-01"}, "protection_ended_on"),
        ({"single_parent": 1}, "single_parent"),
        ({"taken": (0, 0, 0)}, "taken"),
        ({"child_born_on": "2025-06-01"}, "child_born_on"),
        ({"parental_base_pay": Decimal(1)}, "parental_base_pay"),
        ({"local_hourly_agreement": 0}, "local_hourly_agreement"),
        ({"taken_by_father": 0}, "taken_by_father"),
    ],
)
def test_wrong_fields_are_rejected(changes: dict[str, Any], field: str) -> None:
    """Each field of its type."""
    values: dict[str, Any] = {
        "hours": _hours(2, 3),
        "child_born_on": _BORN,
        "taken": _TAKEN,
        "average_daily_hours": Decimal(8),
    } | changes
    with pytest.raises(InvalidInputError) as error:
        HourlyParentalLeaveEvent(**values)

    assert (error.value.field, error.value.feature) == (
        f"HourlyParentalLeaveEvent.{field}",
        "parental_leave",
    )


def test_family_entry_day_and_zero_income_are_inclusive() -> None:
    """Leave starts on family entry, even with no income or previous paid days."""
    first, last = date(2026, 3, 2), date(2026, 3, 3)
    leave = HourlyParentalLeaveEvent(
        _hours(2, 3, hours="12"),
        _BORN,
        _TAKEN,
        Decimal(24),
        entered_family_on=first,
        individual_income=Decimal(0),
        topped_up_days_before=Decimal(0),
    )
    assert leave.within(first, last) == (first, last)
    assert leave.hours_within(first, last) == Decimal(24)
    assert leave.individual_income == leave.topped_up_days_before == Decimal(0)
