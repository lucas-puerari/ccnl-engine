"""The time to pay of a month counted from the calendar, April 2026.

April 2026 starts on a Wednesday: 22 weekdays, Easter Monday on the 6th and
Liberation Day on Saturday the 25th.  A week of 40 hours on five days gives 168
hours and two holidays.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.proration.month.rules import (
    MonthTime,
    WorkerWeek,
    month_time,
    worker_week,
)
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    SicknessEpisode,
)

_D = Decimal
_APRIL = (date(2026, 4, 1), date(2026, 4, 30))
_HOLIDAYS = frozenset({date(2026, 4, 6), date(2026, 4, 25)})
_WEEK = worker_week(None, _D(40), None, 6)


def _day(number: int) -> date:
    return date(2026, 4, number)


def _hours(*items: tuple[int, str]) -> tuple[LeaveHours, ...]:
    return tuple(LeaveHours(_day(n), _D(h)) for n, h in items)


@pytest.mark.parametrize(
    ("days", "rest", "worked", "stated"),
    [
        (None, 6, [0, 1, 2, 3, 4], False),
        (5, 6, [0, 1, 2, 3, 4], True),
        (6, 6, [0, 1, 2, 3, 4, 5], True),
        (5, 0, [1, 2, 3, 4, 5], True),
        (6, 2, [0, 1, 3, 4, 5, 6], True),
    ],
)
def test_the_days_follow_the_weekly_rest(
    days: int | None, rest: int, worked: list[int], *, stated: bool
) -> None:
    """The free days end the week with the rest, evenly among the others."""
    week = worker_week(None, _D(30), days, rest)

    assert list(week.hours) == worked
    assert set(week.hours.values()) == {_D(30) / len(worked)}
    assert (week.total, week.rest, week.stated) == (_D(30), rest, stated)


def test_the_days_the_pattern_states() -> None:
    """The days without hours are not in the week."""
    pattern = WorkPattern(weekday_hours=tuple(map(_D, (8, 0, 4, 0, 0, 8, 0))))

    week = worker_week(pattern, _D(20), 6, 6)

    assert week == WorkerWeek({0: _D(8), 2: _D(4), 5: _D(8)}, 6, stated=True)


def test_a_pattern_of_months_alone() -> None:
    """It says nothing of the week: five days."""
    pattern = WorkPattern(months=frozenset({4}))

    assert worker_week(pattern, _D(40), None, 6) == _WEEK


@pytest.mark.parametrize(
    ("events", "expected"),
    [
        ((), (168, 2, 0, 0)),
        ((SicknessEpisode("s", _day(1), _day(10)),), (112, 1, 56, 0)),
        ((MaternityLeaveEvent(_day(1), date(2026, 8, 31)),), (0, 0, 168, 2)),
        ((GenderViolenceLeaveEvent((_day(7), _day(8))),), (152, 2, 16, 0)),
        ((AbsenceEvent(_day(8), _D(16), end_date=_day(9), working_days=2),), None),
        ((AbsenceEvent(_day(8), _D(3)),), (165, 2, 0, 0)),
        ((AbsenceEvent(_day(8), _D(9), end_date=_day(9)),), (159, 2, 0, 0)),
        ((AbsenceEvent(_day(11), _D(3)),), (168, 2, 0, 0)),
        ((DisabilityPermitEvent((_day(8),), _hours((9, "2"))),), (158, 2, 10, 0)),
        (
            (
                DisabilityPermitEvent(
                    tuple(map(_day, range(8, 23))), (), InsuredPermitKind.MARRIAGE
                ),
            ),
            (168, 2, 0, 0),
        ),
        (
            (
                NursingRestEvent(
                    _hours((8, "2"), (9, "2")), child_born_on=date(2026, 1, 1)
                ),
            ),
            (164, 2, 4, 0),
        ),
        (
            (
                DisabilityPermitEvent((), _hours((8, "5"))),
                NursingRestEvent(_hours((8, "4")), child_born_on=date(2026, 1, 1)),
            ),
            (160, 2, 8, 0),
        ),
    ],
    ids=[
        "none",
        "sickness",
        "maternity",
        "violence",
        "two-days",
        "hours",
        "hours-over-a-day",
        "free-day",
        "permits",
        "marriage",
        "nursing",
        "no-less-than-zero",
    ],
)
def test_what_each_absence_takes(
    events: tuple[object, ...], expected: tuple[int, ...] | None
) -> None:
    """Hours and holidays to pay, then those whose pay the TFR keeps."""
    time = month_time(_APRIL, _WEEK, _HOLIDAYS, events)

    hours, holidays, kept, kept_holidays = expected or (152, 2, 0, 0)
    assert time == MonthTime(_D(hours), holidays, _D(kept), kept_holidays)


def test_a_holiday_on_the_weekly_rest_is_not_here() -> None:
    """With Saturday the rest, the 25th has its own clause; 5 days from Sunday.

    Sundays 5, 12, 19, 26 and the weekdays but Fridays: 4 + 18 days less the 6th.
    """
    week = worker_week(None, _D(40), 5, 5)

    assert month_time(_APRIL, week, _HOLIDAYS, ()) == MonthTime(_D(8 * 21), 1)


def test_the_employed_days_alone() -> None:
    """From the 13th: 14 days and the 25th."""
    span = (_day(13), _day(30))

    assert month_time(span, _WEEK, _HOLIDAYS, ()) == MonthTime(_D(112), 1)
