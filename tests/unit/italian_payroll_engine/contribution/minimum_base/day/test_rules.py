"""The days of the INPS minimum the unpaid absences of a month take.

A month paid in full has 26 days of six-day weeks.  An absence takes one day
each, six for a week absent on all its working days (INPS: "le giornate da
considerare sono sempre sei"); the days of a shorter week are one each or
their share of six (1.20 in a week of five, INPS circ. 64/1998), so three or
four of five have two counts.  March 2026 begins on a Sunday: Mondays are 2,
9, 16, 23 and 30.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.contribution.minimum_base.day.models import (
    WHOLE_MONTH,
    AbsentTime,
)
from italian_payroll_engine.contribution.minimum_base.day.rules import (
    WorkedWeek,
    absent_time,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason

_D = Decimal
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
#: Forty hours on five days, assumed and stated, and on six.
_ASSUMED = WorkedWeek(dict.fromkeys(range(5), _D(8)), stated=False)
_FIVE = WorkedWeek(dict.fromkeys(range(5), _D(8)), stated=True)
_SIX = WorkedWeek(dict.fromkeys(range(6), _D(40) / 6), stated=True)
#: Four days of ten hours.
_FOUR = WorkedWeek(dict.fromkeys(range(4), _D(10)), stated=True)
_UNREAD = MinimumBaseReason.ABSENCE_IN_MONTH
_PARTLY = MinimumBaseReason.WEEK_PARTLY_ABSENT
_WEEK = MinimumBaseReason.WEEK_DAYS_UNKNOWN


def _days(
    first: int, last: int | None = None, count: int | None = None
) -> AbsenceEvent:
    """Return whole days of March 2026 absent, ``count`` when it differs.

    Returns:
        An absence of eight hours a day.
    """
    end = last or first
    days = end - first + 1 if count is None else count
    return AbsenceEvent(
        date(2026, 3, first),
        _D(8) * days,
        end_date=None if last is None else date(2026, 3, last),
        working_days=days,
    )


def _hours(day: int, hours: str, last: int | None = None) -> AbsenceEvent:
    end = None if last is None else date(2026, 3, last)
    return AbsenceEvent(date(2026, 3, day), _D(hours), end_date=end)


def _leave(first: int, last: int, count: int | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 3, first),
        _D(8),
        end_date=date(2026, 3, last),
        no_pay_due=True,
        working_days=count,
    )


@pytest.mark.parametrize(
    ("absences", "week", "days"),
    [
        ([_days(10)], _ASSUMED, 1),
        ([_days(10, 11)], _ASSUMED, 2),
        ([_days(10), _days(10)], _ASSUMED, 1),
        ([_days(10), _days(18), _days(26)], _ASSUMED, 3),
        ([_days(9, 13)], _ASSUMED, 6),
        ([_days(9, 13), _days(17)], _ASSUMED, 7),
        ([_days(9, 14)], _ASSUMED, 6),
        ([_days(9, 14)], _FIVE, 6),
        ([_days(9, 13)], _SIX, 5),
        ([_days(9, 14)], _SIX, 6),
        ([_days(9, 11)], _SIX, 3),
        ([_days(13, 14)], _FIVE, 1),
        ([_leave(9, 20)], _ASSUMED, 12),
        ([_leave(15, 15)], _ASSUMED, 0),
        ([_days(30, 31)], _ASSUMED, 2),
        ([_leave(9, 12)], _FOUR, 6),
        ([_leave(9, 20, count=12)], _ASSUMED, 12),
        ([_leave(13, 14, count=2)], _FIVE, 1),
        ([_leave(9, 13, count=3)], _FIVE, 6),
    ],
    ids=[
        "one-day",
        "two-days",
        "same-day-twice",
        "three-weeks-one-each",
        "whole-week",
        "week-and-day",
        "week-with-saturday-assumed",
        "week-with-saturday-stated",
        "five-of-six",
        "six-of-six",
        "three-of-six",
        "saturday-not-worked",
        "two-weeks-of-leave",
        "leave-on-a-sunday",
        "week-cut-by-the-month",
        "four-day-week",
        "leave-with-its-saturdays",
        "leave-on-a-week-stated",
        "leave-with-another-count",
    ],
)
def test_days_absent(absences: list[AbsenceEvent], week: WorkedWeek, days: int) -> None:
    """One day each, six for a whole week, a day once whoever states it."""
    absent = absent_time(absences, _MARCH, week)

    assert (absent.days, absent.most) == (days, days)
    assert absent.reason is None


@pytest.mark.parametrize(
    ("absences", "week", "days"),
    [
        ([_hours(10, "7.99")], _FIVE, 0),
        ([_hours(10, "8")], _FIVE, 1),
        ([_hours(10, "3"), _hours(10, "5")], _FIVE, 1),
        ([_hours(10, "3"), _hours(11, "5")], _FIVE, 0),
        ([_hours(10, "6.66")], _SIX, 1),
        ([_hours(10, "6.65")], _ASSUMED, 0),
        ([_hours(10, "16", last=11)], _FIVE, 2),
        ([_hours(9, "13.33", last=10)], _SIX, 2),
        ([_hours(9, "5"), _days(10)], _FIVE, 1),
    ],
    ids=[
        "part-of-a-day",
        "whole-day",
        "two-parts-of-a-day",
        "parts-of-two-days",
        "day-of-six",
        "less-than-any-day",
        "two-days",
        "two-days-of-six",
        "hours-and-a-day",
    ],
)
def test_hours_absent(
    absences: list[AbsenceEvent], week: WorkedWeek, days: int
) -> None:
    """A day paid for some hours is a day paid; its whole hours are not."""
    absent = absent_time(absences, _MARCH, week)

    assert (absent.days, absent.most) == (days, days)


@pytest.mark.parametrize(
    ("absences", "week", "counts", "reason"),
    [
        ([_days(9, 11)], _ASSUMED, (3, 4), _PARTLY),
        ([_days(9, 12)], _FIVE, (4, 5), _PARTLY),
        ([_days(9, 11), _days(16, 19)], _FIVE, (7, 9), _PARTLY),
        ([_days(9)], _FOUR, (1, 2), _PARTLY),
        ([_days(9), _days(11)], _FOUR, (2, 3), _PARTLY),
        ([_days(13, 14)], _ASSUMED, (1, 2), _WEEK),
        ([_days(12, 14)], _ASSUMED, (2, 3), _WEEK),
        ([_leave(12, 14, count=3)], _ASSUMED, (2, 3), _WEEK),
        ([_days(14)], _ASSUMED, (0, 1), _WEEK),
        ([_days(9, 13, count=2)], _FIVE, (0, 6), _UNREAD),
        ([_days(9, 13, count=2), _days(17)], _FIVE, (1, 7), _UNREAD),
        ([_days(15)], _FIVE, (0, 1), _UNREAD),
        ([_hours(10, "6.66")], _ASSUMED, (0, 1), _WEEK),
        ([_hours(10, "3"), _hours(10, "4")], _ASSUMED, (0, 1), _WEEK),
        ([_hours(9, "12", last=10)], _FIVE, (0, 2), _UNREAD),
        ([_hours(14, "8")], _FIVE, (0, 27), _UNREAD),
        ([_hours(2, "16")], _FIVE, (0, 27), _UNREAD),
        ([_hours(2, "40", last=3)], _FIVE, (0, 27), _UNREAD),
        ([_hours(2, "8"), _hours(2, "8")], _FIVE, (0, 27), _UNREAD),
        ([_hours(2, "168"), _days(10)], _FIVE, (1, 27), _UNREAD),
        ([_hours(2, "14.66")], _ASSUMED, (0, 27), _UNREAD),
        ([_hours(14, "8")], _ASSUMED, (0, 1), _WEEK),
        ([_days(14), _days(9, 13, count=2)], _ASSUMED, (0, 6), _UNREAD),
    ],
    ids=[
        "three-of-five",
        "four-of-five",
        "two-weeks",
        "one-of-four",
        "two-of-four",
        "saturday-of-an-assumed-week",
        "three-with-a-saturday",
        "leave-with-a-saturday",
        "saturday-alone",
        "two-of-a-week",
        "two-of-a-week-and-a-day",
        "working-day-on-a-sunday",
        "day-of-five-or-of-six",
        "two-parts-of-either",
        "part-of-two-days",
        "hours-of-no-working-day",
        "two-days-on-one-date",
        "a-week-on-two-dates",
        "two-days-in-two-events",
        "the-month-on-one-date",
        "a-day-of-five-and-one-of-six",
        "hours-of-a-saturday",
        "saturday-and-two-of-a-week",
    ],
)
def test_days_of_several_counts(
    absences: list[AbsenceEvent],
    week: WorkedWeek,
    counts: tuple[int, int],
    reason: MinimumBaseReason,
) -> None:
    """The fewest and the most days; the hours are what the absences state."""
    absent = absent_time(absences, _MARCH, week)

    assert (absent.days, absent.most) == counts
    assert absent.reason is reason
    assert absent.hours == sum((event.hours for event in absences), _D(0))


@pytest.mark.parametrize(
    ("absence", "week", "days"),
    [
        (_hours(2, "15.99"), _FIVE, 1),
        (_hours(2, "14.65"), _ASSUMED, 1),
        (_hours(2, "48", last=7), _ASSUMED, 6),
        (replace(_leave(2, 6), hours=_D(168)), _FIVE, 6),
        (replace(_days(2), hours=_D(168)), _FIVE, 1),
    ],
    ids=["long-shift", "long-shift-assumed", "week-of-six", "leave", "working-days"],
)
def test_hours_past_the_day_that_name_no_other_day(
    absence: AbsenceEvent, week: WorkedWeek, days: int
) -> None:
    """Less than one more day, or the days said another way: no total."""
    absent = absent_time([absence], _MARCH, week)

    assert (absent.days, absent.most, absent.reason) == (days, days, None)


def test_a_part_week_never_counts_past_the_month() -> None:
    """Employed to Thursday 12: Monday to Wednesday are at most four days."""
    span = (date(2026, 3, 1), date(2026, 3, 12))
    absent = absent_time([_days(9, 11)], span, _FIVE)
    shorter = absent_time([_days(9, 11)], (span[0], date(2026, 3, 11)), _FIVE)

    assert (absent.days, absent.most) == (3, 4)
    assert (shorter.days, shorter.most) == (3, 3)


@pytest.mark.parametrize(
    "absences", [[_leave(1, 31)], [_leave(2, 13), _leave(16, 31)]], ids=["one", "two"]
)
def test_a_month_absent_on_every_working_day(absences: list[AbsenceEvent]) -> None:
    """Nothing is left to pay, whatever the days of the month."""
    absent = absent_time(absences, _MARCH, _ASSUMED)

    assert (absent.days, absent.most, absent.reason) == (WHOLE_MONTH, WHOLE_MONTH, None)


def test_a_hire_absent_on_every_day_since() -> None:
    """Hired on Monday 30 March, away on 30 and 31: nothing to pay."""
    span = (date(2026, 3, 30), date(2026, 3, 31))

    assert absent_time([_days(30, 31)], span, _FIVE).days == WHOLE_MONTH


def test_an_absence_past_the_month_says_no_hours() -> None:
    """From 30 March to 1 April: at most the two days of March."""
    event = AbsenceEvent(
        date(2026, 3, 30), _D(24), end_date=date(2026, 4, 1), working_days=3
    )

    assert absent_time([event], _MARCH, _FIVE) == AbsentTime(0, 2, None, _UNREAD)
    assert absent_time([event, _days(10)], _MARCH, _FIVE) == AbsentTime(
        1, 3, None, _UNREAD
    )


@pytest.mark.parametrize(
    ("others", "days"), [((), (0, 1)), ((_days(10),), (1, 2))], ids=["alone", "two"]
)
def test_an_absence_paid_in_part_says_no_hours(
    others: tuple[AbsenceEvent, ...], days: tuple[int, int]
) -> None:
    """A day of a reason the CCNL pays in part is unpaid at most."""
    event = AbsenceEvent(date(2026, 3, 18), _D(8), reason="partly", working_days=1)
    absent = absent_time([*others, event], _MARCH, _FIVE, frozenset({"partly"}))

    assert absent == AbsentTime(*days, None, _UNREAD)


@pytest.mark.parametrize(
    ("absent", "found"),
    [
        (AbsentTime(), False),
        (AbsentTime(0, 1, _D(0)), True),
        (AbsentTime(0, 0, _D(3)), True),
        (AbsentTime(0, 0, None), True),
    ],
)
def test_whether_some_time_is_absent(absent: AbsentTime, *, found: bool) -> None:
    """The days, the hours or neither known: the month is not paid in full."""
    assert absent.any is found
