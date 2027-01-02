"""Payable days and share of a monthly pay of a partly employed month.

Every expected value is counted on the calendar by hand: 1 February 2026
and 1 March 2026 are Sundays, 1 April 2026 a Wednesday, 1 January 2026 a
Thursday and 1 February 2028 (leap year) a Tuesday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.proration.rules import (
    MonthProration,
    month_working_days,
    payable_days,
)

_BY_26 = DailyDivisorMethod.BY_26
_BY_30 = DailyDivisorMethod.BY_30
_BY_HOURLY = DailyDivisorMethod.BY_HOURLY
_BY_MONTH_HOURS = DailyDivisorMethod.BY_MONTH_HOURS


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [
        # 15 March is a Sunday: 16-21, 23-28, 30-31.
        pytest.param(date(2026, 3, 15), date(2026, 3, 31), 14, id="mid-month-hire"),
        pytest.param(date(2026, 3, 31), date(2026, 3, 31), 1, id="hire-last-day"),
        pytest.param(date(2026, 3, 1), date(2026, 3, 1), 0, id="sunday-only"),
        # April 1-15: Sundays 5 and 12 left out.
        pytest.param(date(2026, 4, 1), date(2026, 4, 15), 13, id="mid-termination"),
        # February 2026: 2-7 and 9-14.
        pytest.param(date(2026, 2, 1), date(2026, 2, 14), 12, id="february"),
        pytest.param(date(2026, 2, 2), date(2026, 2, 28), 24, id="february-hire"),
        # Leap February 2028: 29 days, Sundays 6, 13, 20, 27.
        pytest.param(date(2028, 2, 1), date(2028, 2, 29), 25, id="leap-february"),
        # January 2026 has 27 Mondays to Saturdays; 1 and 6 are holidays.
        pytest.param(date(2026, 1, 1), date(2026, 1, 31), 27, id="27-day-month"),
        pytest.param(date(2026, 1, 1), date(2026, 1, 6), 5, id="holidays-count"),
    ],
)
def test_by_26_counts_mondays_to_saturdays(
    first: date, last: date, expected: int
) -> None:
    """Sundays are not paid days; a weekday public holiday is."""
    assert payable_days(_BY_26, first, last) == expected


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [
        pytest.param(date(2026, 1, 16), date(2026, 1, 31), 15, id="31-day-to-end"),
        pytest.param(date(2026, 1, 31), date(2026, 1, 31), 1, id="31st-only"),
        pytest.param(date(2026, 4, 16), date(2026, 4, 30), 15, id="30-day-to-end"),
        pytest.param(date(2026, 4, 1), date(2026, 4, 15), 15, id="30-day-from-1st"),
        pytest.param(date(2026, 2, 15), date(2026, 2, 28), 16, id="february-to-end"),
        pytest.param(date(2026, 2, 1), date(2026, 2, 14), 14, id="february-from-1st"),
        pytest.param(date(2028, 2, 1), date(2028, 2, 28), 28, id="leap-before-end"),
        pytest.param(date(2028, 2, 15), date(2028, 2, 29), 16, id="leap-to-end"),
    ],
)
def test_by_30_counts_a_commercial_month(
    first: date, last: date, expected: int
) -> None:
    """A span to the month end runs to day 30; day 31 counts as day 30."""
    assert payable_days(_BY_30, first, last) == expected


def test_by_hourly_counts_mondays_to_fridays() -> None:
    """16-30 April 2026: 16-17, 20-24 and 27-30 are 11 weekdays."""
    assert payable_days(_BY_HOURLY, date(2026, 4, 16), date(2026, 4, 30)) == 11


@pytest.mark.parametrize("hours", [None, Decimal("7.6")])
def test_daily_quota_divides_by_26(hours: Decimal | None) -> None:
    """Fourteen payable days are fourteen twenty-sixths, even with hours stated."""
    proration = MonthProration.of(
        _BY_26, (date(2026, 3, 15), date(2026, 3, 31)), daily_hours=hours
    )

    assert proration is not None
    assert (proration.units, proration.divisor) == (Decimal(14), Decimal(26))
    assert proration.daily_hours is None
    assert not proration.full


def test_more_payable_days_than_the_divisor_pay_one_month() -> None:
    """2-31 January 2026 holds 26 payable days: a whole monthly pay."""
    proration = MonthProration.of(_BY_26, (date(2026, 1, 2), date(2026, 1, 31)))

    assert proration is not None
    assert proration.full


def test_hourly_quota_reads_the_hourly_divisor() -> None:
    """Eleven weekdays of 7.6 hours are 83.6 of 165 monthly hours."""
    proration = MonthProration.of(
        _BY_HOURLY,
        (date(2026, 4, 16), date(2026, 4, 30)),
        hourly_divisor=Decimal(165),
        daily_hours=Decimal("7.6"),
    )

    assert proration is not None
    assert (proration.first, proration.last) == (date(2026, 4, 16), date(2026, 4, 30))
    assert proration.units == Decimal("83.6")
    assert proration.divisor == Decimal(165)
    assert proration.least == Decimal(0)


@pytest.mark.parametrize(
    ("hourly_divisor", "daily_hours"),
    [
        pytest.param(None, Decimal("7.6"), id="no-hourly-divisor"),
        pytest.param(Decimal(165), None, id="no-daily-hours"),
    ],
)
def test_hourly_quota_without_its_figures_is_no_rule(
    hourly_divisor: Decimal | None, daily_hours: Decimal | None
) -> None:
    """``by_hourly`` needs both hour figures to give a quota."""
    proration = MonthProration.of(
        _BY_HOURLY,
        (date(2026, 4, 16), date(2026, 4, 30)),
        hourly_divisor=hourly_divisor,
        daily_hours=daily_hours,
    )

    assert proration is None


def test_a_quota_of_one_25th_pays_the_mondays_to_saturdays() -> None:
    """15-30 June 2026: 14 Mondays to Saturdays at a 25th."""
    span = (date(2026, 6, 15), date(2026, 6, 30))
    proration = MonthProration.of(DailyDivisorMethod.BY_25, span)

    assert proration is not None
    assert (proration.days, proration.divisor, proration.units) == (
        14,
        Decimal(25),
        Decimal(14),
    )
    assert proration.absent_days is None
    assert not proration.full


@pytest.mark.parametrize(
    ("first", "units", "absent"),
    [
        # June 2026 has 26 Mondays to Saturdays, half is 13.
        (date(2026, 6, 10), Decimal(17), 8),  # 18 present: 25 - 8 absent
        (date(2026, 6, 16), Decimal(12), 13),  # 13 present, exactly half
        (date(2026, 6, 17), Decimal(12), None),  # 12 present, below half
        (date(2026, 6, 1), Decimal(25), 0),  # the whole month
    ],
)
def test_past_half_the_month_the_absent_days_are_deducted(
    first: date, units: Decimal, absent: int | None
) -> None:
    """Attività minerarie operai art. 9 c. 5: presences below half, else absences."""
    span = (first, date(2026, 6, 30))
    proration = MonthProration.of(DailyDivisorMethod.BY_25, span, absent_past_half=True)

    assert proration is not None
    assert (proration.units, proration.absent_days) == (units, absent)
    assert proration.full is (units == Decimal(25))


def test_absent_days_never_take_the_share_below_zero() -> None:
    """More absent days than the divisor: nothing, not a negative share."""
    proration = MonthProration(
        method=DailyDivisorMethod.BY_25,
        first=date(2026, 6, 1),
        last=date(2026, 6, 30),
        days=14,
        divisor=Decimal(25),
        absent_days=26,
    )

    assert proration.units == Decimal(0)


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        # March 2026: 2-6, 9-13, 16-20, 23-27, 30-31.
        pytest.param(date(2026, 3, 15), 22, id="march"),
        # February 2026: four whole weeks from Monday 2.
        pytest.param(date(2026, 2, 1), 20, id="february"),
        # January 2026: 1-2, 5-9, 12-16, 19-23, 26-30; holidays 1 and 6 count.
        pytest.param(date(2026, 1, 31), 22, id="holidays-count"),
        # Leap February 2028: 1-4, 7-11, 14-18, 21-25, 28-29.
        pytest.param(date(2028, 2, 29), 21, id="leap-february"),
    ],
)
def test_month_working_days_are_its_mondays_to_fridays(
    day: date, expected: int
) -> None:
    """The divisor of ``by_month_hours`` changes with the month."""
    assert month_working_days(day) == Decimal(expected)


def test_month_hours_quota_divides_by_the_working_days_of_the_month() -> None:
    """16-31 March 2026: 16-20, 23-27 and 30-31 are 12 of 22 working days."""
    proration = MonthProration.of(
        _BY_MONTH_HOURS, (date(2026, 3, 16), date(2026, 3, 31))
    )

    assert proration is not None
    assert (proration.units, proration.divisor) == (Decimal(12), Decimal(22))
    assert proration.daily_hours is None
    assert not proration.full


def test_daily_quota_divides_by_22() -> None:
    """16-31 March 2026: 12 Mondays to Fridays are 12 twenty-seconds."""
    proration = MonthProration.of(
        DailyDivisorMethod.BY_22, (date(2026, 3, 16), date(2026, 3, 31))
    )

    assert proration is not None
    assert (proration.units, proration.divisor) == (Decimal(12), Decimal(22))
    assert not proration.full


def test_a_month_of_23_working_days_pays_one_monthly_pay_by_22() -> None:
    """2-31 March 2026 holds 22 Mondays to Fridays: a whole monthly pay."""
    proration = MonthProration.of(
        DailyDivisorMethod.BY_22, (date(2026, 3, 2), date(2026, 3, 31))
    )

    assert proration is not None
    assert proration.full


@pytest.mark.parametrize(
    ("method", "day", "expected"),
    [
        (_BY_26, date(2026, 3, 9), 0),
        (_BY_26, date(2026, 3, 10), 1),
        (_BY_26, date(2026, 3, 15), 1),
        (DailyDivisorMethod.BY_22, date(2026, 3, 14), 1),
        (DailyDivisorMethod.BY_22, date(2026, 3, 15), 0),
        (_BY_30, date(2026, 3, 9), 1),
    ],
    ids=["rest", "tuesday", "sunday", "saturday", "day-before", "commercial"],
)
def test_the_week_ends_with_the_rest_of_the_worker(
    method: DailyDivisorMethod, day: date, expected: int
) -> None:
    """Rest on Monday: the day before it is free too in a week of five days."""
    assert payable_days(method, day, day, 0) == expected


def test_the_working_days_of_a_month_with_the_rest_on_monday() -> None:
    """March 2026: five Tuesdays and four Wednesdays to Saturdays, 21 days.

    From the 16th they are 17-21, 24-28 and 31, eleven.
    """
    assert month_working_days(date(2026, 3, 9), 0) == Decimal(21)
    proration = MonthProration.of(
        _BY_MONTH_HOURS, (date(2026, 3, 16), date(2026, 3, 31)), rest_day=0
    )
    assert proration is not None
    assert (proration.units, proration.divisor) == (Decimal(11), Decimal(21))


def test_the_days_not_covered_follow_the_rest_too() -> None:
    """1-20 May 2026, rest on Monday: 17 days of 27, 10 taken from 25."""
    proration = MonthProration.of(
        DailyDivisorMethod.BY_25,
        (date(2026, 5, 1), date(2026, 5, 20)),
        absent_past_half=True,
        rest_day=0,
    )
    assert proration is not None
    assert (proration.days, proration.absent_days) == (17, 10)


@pytest.mark.parametrize(
    ("first", "last", "units"),
    [
        # 2-6 and 9-12 February are 9 of 20 weekdays: 175 less 11 x 8 = 87.
        pytest.param(date(2026, 2, 1), date(2026, 2, 12), 87, id="short-month"),
        # The month starts on a Sunday: no hour is missed.
        pytest.param(date(2026, 2, 2), date(2026, 2, 28), 175, id="first-monday"),
        # 16-31 July are 12 of 23 weekdays: 175 less 11 x 8 = 87, not 96.
        pytest.param(date(2026, 7, 16), date(2026, 7, 31), 87, id="long-month"),
        # 1-10 September are 8 of 22: 175 less 112 is 63, the 64 worked stay.
        pytest.param(date(2026, 9, 1), date(2026, 9, 10), 64, id="hours-worked"),
        # One weekday of July: 175 less 176 leaves nothing, its 8 hours stay.
        pytest.param(date(2026, 7, 31), date(2026, 7, 31), 8, id="one-day"),
        # 17-31 July are 11 of 23: 88 worked, half of the month off leaves 87.
        pytest.param(date(2026, 7, 17), date(2026, 7, 31), 87, id="half-month"),
        # A Sunday alone is no work, whatever the hours of the month.
        pytest.param(date(2026, 2, 1), date(2026, 2, 1), 0, id="sunday-only"),
    ],
)
def test_less_hours_deducts_the_hours_not_worked(
    first: date, last: date, units: int
) -> None:
    """Chimica art. 16: the monthly pay less 1/175 for each hour not worked."""
    proration = MonthProration.of(
        _BY_HOURLY,
        (first, last),
        hourly_divisor=Decimal(175),
        daily_hours=Decimal(8),
        less_hours=True,
    )

    assert proration is not None
    assert proration.units == units


def test_hours_deducted_are_named() -> None:
    """1-12 February 2026: 88 hours come off the monthly pay."""
    span = (date(2026, 2, 1), date(2026, 2, 12))

    deducted, worked = (
        MonthProration.of(
            _BY_HOURLY,
            span,
            hourly_divisor=Decimal(175),
            daily_hours=Decimal(8),
            less_hours=less_hours,
        )
        for less_hours in (True, False)
    )

    assert deducted is not None
    assert worked is not None
    assert (deducted.absent_hours, worked.absent_hours) == (Decimal(88), None)


@pytest.mark.parametrize("share", ["0.5", "1"])
def test_a_clause_pays_a_share_of_the_month(share: str) -> None:
    """Twelve days of February and half of a month: 13 twenty-sixths."""
    span = date(2026, 2, 1), date(2026, 2, 15)
    counted = MonthProration.of(DailyDivisorMethod.BY_26, span)
    assert counted is not None
    assert counted.units == 12
    paid = counted.paying(Decimal(share))
    assert paid.units == 26 * Decimal(share)
    assert paid.full is (share == "1")
    assert (paid.days, paid.divisor, paid.last) == (12, Decimal(26), span[1])
