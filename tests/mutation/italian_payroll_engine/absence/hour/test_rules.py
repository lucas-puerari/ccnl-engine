"""The daily quotas the hours of an absence are held to."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.hour.rules import (
    beyond_its_dates,
    days_deducted,
    mean_share,
    over_an_even_day,
    share_on,
)
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import WorkPattern
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_EVEN = HourlyTerms()


def _off(
    hours: str, first: int, last: int | None = None, days: int | None = None
) -> AbsenceEvent:
    """Return an absence of April 2026, whose 6th is a Monday.

    Returns:
        The absence, of hours unless ``days`` states its working days.
    """
    return AbsenceEvent(
        date(2026, 4, first),
        Decimal(hours),
        end_date=None if last is None else date(2026, 4, last),
        working_days=days,
    )


@pytest.mark.parametrize(
    ("hours", "last", "expected"),
    [("4", None, None), ("4.01", None, "1"), ("8", None, "1"), ("8", 9, None)],
    ids=["a-day", "past-a-day", "two-days", "two-days-over-two-dates"],
)
def test_the_hours_of_a_date_stop_at_its_quota(
    hours: str, last: int | None, expected: str | None
) -> None:
    """Four hours make a day here: nothing is held to it up to four a date."""
    event = _off(hours, 8, last)

    days = days_deducted(event, (event,), Decimal(4), 1, _EVEN)

    assert days == (None if expected is None else Decimal(expected))


def test_two_absences_share_the_quota_of_their_date() -> None:
    """Six hours and two on a date of four: 6/8 and 2/8 of its quota."""
    long, short = _off("6", 8), _off("2", 8)
    both = (long, short)

    assert days_deducted(long, both, Decimal(4), 1, _EVEN) == Decimal("0.75")
    assert days_deducted(short, both, Decimal(4), 1, _EVEN) == Decimal("0.25")
    assert days_deducted(short, (_off("6", 9), short), Decimal(4), 1, _EVEN) is None


def test_only_the_dates_past_their_quota_are_held() -> None:
    """Three hours a day on the 8th and 9th, three more on the 9th.

    The range deducts 3/4 of a day on the 8th and half of the 9th, whose six
    hours of four are shared.
    """
    two_days, late = _off("6", 8, 9), _off("3", 9)
    both = (two_days, late)

    assert days_deducted(two_days, both, Decimal(4), 1, _EVEN) == Decimal("1.25")
    assert days_deducted(late, both, Decimal(4), 1, _EVEN) == Decimal("0.5")


@pytest.mark.parametrize(
    ("last", "rests", "expected"),
    [(12, 1, "6"), (12, 2, "5"), (12, 0, "7"), (11, 1, "6"), (19, 1, "12")],
    ids=["six-of-a-week", "five-at-22", "seven-at-30", "six-dates", "two-weeks"],
)
def test_a_week_leaves_out_its_rest_days(last: int, rests: int, expected: str) -> None:
    """From Monday 6 April, 200 hours at four a day: one quota a day counted."""
    event = _off("200", 6, last)

    days = days_deducted(event, (event,), Decimal(4), rests, _EVEN)

    assert days == Decimal(expected)
    assert str(days) == expected


def test_the_hours_on_a_day_off_whole_deduct_nothing() -> None:
    """The 8th is a day off: hours on it are in its quota, those of the 9th stay."""
    whole = _off("4", 8, days=1)
    same, across = _off("2", 8), _off("6", 8, 9)

    assert days_deducted(same, (whole, same), Decimal(4), 1, _EVEN) == Decimal(0)
    assert days_deducted(across, (whole, across), Decimal(4), 1, _EVEN) == Decimal(1)


@pytest.mark.parametrize(
    ("hours", "last", "beyond"),
    [("12", None, False), ("12.5", None, True), ("24", 9, False), ("25", 9, True)],
)
def test_twelve_hours_are_the_most_a_date_holds(
    hours: str, last: int | None, beyond: bool
) -> None:
    """Past 12 hours for each date the dates are not those of the hours."""
    assert beyond_its_dates(_off(hours, 8, last)) is beyond


_CHANGES = (
    (date(2026, 4, 1), Decimal(1)),
    (date(2026, 4, 9), Decimal("0.5")),
    (date(2026, 4, 16), Decimal("0.25")),
)


@pytest.mark.parametrize(
    ("day", "share"), [(8, "1"), (9, "0.5"), (15, "0.5"), (16, "0.25"), (30, "0.25")]
)
def test_the_hours_in_force_are_those_of_the_date(day: int, share: str) -> None:
    """Full time to the 8th, half to the 15th and a quarter from the 16th."""
    terms = HourlyTerms(hours_changes=_CHANGES, day_share=Decimal("0.25"))

    assert share_on(date(2026, 4, day), terms) == Decimal(share)


def test_without_a_change_the_share_is_that_of_the_run() -> None:
    """The hours of the run hold on every date."""
    assert share_on(date(2026, 4, 8), HourlyTerms(day_share=Decimal("0.6"))) == Decimal(
        "0.6"
    )


@pytest.mark.parametrize(
    ("hours", "last", "week_days", "over"),
    [
        ("4", None, None, False),
        ("4.1", None, None, True),
        ("8", 9, None, False),
        ("8.2", 9, None, True),
        ("3.4", None, 6, True),
        ("3.3", None, 6, False),
    ],
)
def test_more_hours_than_an_even_day(
    hours: str, last: int | None, week_days: int | None, over: bool
) -> None:
    """Half of 40 hours: four on each of five days, 3.33 on each of six."""
    terms = HourlyTerms(
        full_time_weekly_hours=Decimal(40), full_time_week_days=week_days
    )

    assert over_an_even_day(_off(hours, 8, last), terms, Decimal("0.5")) is over


def test_a_stated_pattern_or_no_week_shows_nothing() -> None:
    """The pattern settles it; without the full-time week no day is known."""
    week = WorkPattern(weekday_hours=tuple(Decimal(h) for h in (4, 4, 4, 4, 4, 0, 0)))
    stated = HourlyTerms(full_time_weekly_hours=Decimal(40), pattern=week)

    assert not over_an_even_day(_off("8", 8), stated, Decimal("0.5"))
    assert not over_an_even_day(_off("8", 8), HourlyTerms(), Decimal("0.5"))


_HALVED = HourlyTerms(
    hours_changes=((date(2026, 4, 1), Decimal(1)), (date(2026, 4, 9), Decimal("0.5"))),
    day_share=Decimal("0.5"),
)


@pytest.mark.parametrize(
    ("first", "last", "share"),
    [(6, 8, "1"), (8, 9, "0.75"), (7, 10, "0.75"), (9, 9, "0.5")],
)
def test_the_mean_share_of_the_dates(first: int, last: int, share: str) -> None:
    """Full time to the 8th and half from the 9th."""
    assert mean_share(_off("8", first, last), _HALVED) == Decimal(share)


def test_the_hours_across_a_change_are_those_of_each_date() -> None:
    """The 8th has a day of eight hours and the 9th one of four, six in the mean.

    Twelve hours fill both; of fifteen, two mean days are left.  With the 8th
    held by a whole day the twelve are all of the 9th, which stops at its four:
    two thirds of six.
    """
    both, more, held = _off("12", 8, 9), _off("15", 8, 9), _off("8", 8, days=1)

    assert days_deducted(both, (both,), Decimal(6), 1, _HALVED) is None
    assert days_deducted(more, (more,), Decimal(6), 1, _HALVED) == Decimal(2)
    assert days_deducted(both, (held, both), Decimal(6), 1, _HALVED) == Decimal(
        "0.666666666667"
    )


def test_two_absences_share_a_date_after_the_change() -> None:
    """Eight hours on the 8th, four on the 9th and two more on the 9th.

    The 9th stops at four: 2.6667 of the first absence, 10.6667 with the 8th or
    1.7778 mean days, and 1.3333 of the second, a third of its day.
    """
    both, beside = _off("12", 8, 9), _off("2", 9)

    first = days_deducted(both, (both, beside), Decimal(6), 1, _HALVED)
    second = days_deducted(beside, (both, beside), Decimal(4), 1, _HALVED)

    assert first == Decimal("1.777777777778")
    assert second == Decimal("0.333333333333")
