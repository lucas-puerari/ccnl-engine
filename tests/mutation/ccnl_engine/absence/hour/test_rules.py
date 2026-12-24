"""The daily quotas the hours of an absence are held to."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.absence.hour.rules import beyond_its_dates, days_deducted
from ccnl_engine.event.facade import AbsenceEvent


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

    days = days_deducted(event, (event,), Decimal(4), 1)

    assert days == (None if expected is None else Decimal(expected))


def test_two_absences_share_the_quota_of_their_date() -> None:
    """Six hours and two on a date of four: 6/8 and 2/8 of its quota."""
    long, short = _off("6", 8), _off("2", 8)
    both = (long, short)

    assert days_deducted(long, both, Decimal(4), 1) == Decimal("0.75")
    assert days_deducted(short, both, Decimal(4), 1) == Decimal("0.25")
    assert days_deducted(short, (_off("6", 9), short), Decimal(4), 1) is None


def test_only_the_dates_past_their_quota_are_held() -> None:
    """Three hours a day on the 8th and 9th, three more on the 9th.

    The range deducts 3/4 of a day on the 8th and half of the 9th, whose six
    hours of four are shared.
    """
    two_days, late = _off("6", 8, 9), _off("3", 9)
    both = (two_days, late)

    assert days_deducted(two_days, both, Decimal(4), 1) == Decimal("1.25")
    assert days_deducted(late, both, Decimal(4), 1) == Decimal("0.5")


@pytest.mark.parametrize(
    ("last", "rests", "expected"),
    [(12, 1, "6"), (12, 2, "5"), (12, 0, "7"), (11, 1, "6"), (19, 1, "12")],
    ids=["six-of-a-week", "five-at-22", "seven-at-30", "six-dates", "two-weeks"],
)
def test_a_week_leaves_out_its_rest_days(last: int, rests: int, expected: str) -> None:
    """From Monday 6 April, 200 hours at four a day: one quota a day counted."""
    event = _off("200", 6, last)

    days = days_deducted(event, (event,), Decimal(4), rests)

    assert days == Decimal(expected)
    assert str(days) == expected


def test_the_hours_on_a_day_off_whole_deduct_nothing() -> None:
    """The 8th is a day off: hours on it are in its quota, those of the 9th stay."""
    whole = _off("4", 8, days=1)
    same, across = _off("2", 8), _off("6", 8, 9)

    assert days_deducted(same, (whole, same), Decimal(4), 1) == Decimal(0)
    assert days_deducted(across, (whole, across), Decimal(4), 1) == Decimal(1)


@pytest.mark.parametrize(
    ("hours", "last", "beyond"),
    [("12", None, False), ("12.5", None, True), ("24", 9, False), ("25", 9, True)],
)
def test_twelve_hours_are_the_most_a_date_holds(
    hours: str, last: int | None, beyond: bool
) -> None:
    """Past 12 hours for each date the dates are not those of the hours."""
    assert beyond_its_dates(_off(hours, 8, last)) is beyond
