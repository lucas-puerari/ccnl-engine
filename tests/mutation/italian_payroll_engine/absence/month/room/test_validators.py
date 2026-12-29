"""A day of July 2026 held by two absences: refused beside a suspension."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.month.room.validators import check_days_held_once
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)

_JULY = date(2026, 7, 1), date(2026, 7, 31)


def _parental(first: int, last: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 7, first),
        date(2026, 7, last),
        date(2020, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


def _off(day: int, days: int | None = 1) -> AbsenceEvent:
    return AbsenceEvent(date(2026, 7, day), Decimal(8), working_days=days)


_MATERNITY = MaternityLeaveEvent(date(2026, 7, 1), date(2026, 7, 10))
_INJURY = WorkInjuryEvent(date(2026, 7, 10), date(2026, 7, 12))


@pytest.mark.parametrize(
    ("events", "message"),
    [
        (
            (_parental(1, 20), _parental(10, 31)),
            "ParentalLeaveEvent and ParentalLeaveEvent both hold 2026-07-10",
        ),
        (
            (_parental(1, 20), _off(20)),
            "ParentalLeaveEvent and AbsenceEvent both hold 2026-07-20",
        ),
        (
            (_off(1), _MATERNITY),
            "AbsenceEvent and MaternityLeaveEvent both hold 2026-07-01",
        ),
        ((_parental(1, 2), _off(6), _off(6)), "AbsenceEvent and AbsenceEvent both"),
    ],
)
def test_a_day_held_twice_is_refused(events: tuple[object, ...], message: str) -> None:
    """INPS would pay it twice, or the second absence deduct nothing."""
    with pytest.raises(InvalidInputError, match=message) as raised:
        check_days_held_once(events, _JULY)
    assert raised.value.feature == "absence"
    assert raised.value.field == type(events[-1]).__name__


@pytest.mark.parametrize(
    "events",
    [
        (_parental(1, 20), _parental(21, 31)),
        (_parental(1, 20), _off(20, None)),
        (_off(6), _off(6)),
        (_MATERNITY, _INJURY),
        (_parental(1, 10), _INJURY),
        (
            _parental(1, 10),
            NursingRestEvent(
                (LeaveHours(date(2026, 7, 10), Decimal(2)),), date(2026, 1, 15)
            ),
        ),
        (_MATERNITY, WorkInjuryEvent(date(2026, 7, 8), date(2026, 7, 9))),
    ],
)
def test_other_days_are_accepted(events: tuple[object, ...]) -> None:
    """Hours, the day of an injury, and two suspensions the employer pays."""
    check_days_held_once(events, _JULY)


def test_without_an_employed_month_nothing_is_checked() -> None:
    """The handlers refuse a leave out of the month by themselves."""
    check_days_held_once((_parental(1, 20), _parental(1, 20)), None)
