"""The waiting days of a vertical part time, in units of the divisor.

June 2026: Monday 8 to Wednesday 10 are days of work, Thursday 11 to Sunday 14
are off.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.day.unit.rules import segment_units
from italian_payroll_engine.sickness.term.rules import DailyQuota

_HALF = Decimal("0.5")
_ONE = Decimal(1)
_ZERO = Decimal(0)
_OFF = frozenset({3, 4, 5, 6})
_WEEK = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), days_off=_OFF)


def _segment(
    first: int,
    last: int,
    rate: Decimal = _ZERO,
    kind: SickDayKind = SickDayKind.CARENZA,
) -> SickDaySegment:
    return SickDaySegment(
        date(2026, 6, first), date(2026, 6, last), 1, kind, _ZERO, rate
    )


@pytest.mark.parametrize(
    ("first", "last", "rate", "expected"),
    [
        pytest.param(8, 10, _ZERO, 3, id="days-of-work"),
        pytest.param(10, 12, _ZERO, 1, id="one-day-of-work"),
        pytest.param(11, 13, _ZERO, 0, id="days-off"),
        pytest.param(11, 13, _HALF, 0, id="days-off-half-paid"),
        pytest.param(11, 13, _ONE, 3, id="days-off-paid-whole"),
    ],
)
def test_a_waiting_day_off_counts_for_nothing(
    first: int, last: int, rate: Decimal, expected: int
) -> None:
    """Unless the CCNL pays it whole: then it is taken off and paid back."""
    units = segment_units((_segment(first, last, rate),), _WEEK)
    assert units == (Decimal(expected),)


def test_a_worker_without_sick_pay_loses_the_days_of_work_alone() -> None:
    """The rate of the CCNL is not the worker's: Wednesday of three days."""
    segments = (_segment(10, 12, _ONE),)
    assert segment_units(segments, _WEEK, unpaid=True) == (_ONE,)


def test_the_indemnified_days_stay_those_of_the_week() -> None:
    """11-13 June waiting, off; 14 June is Sunday; 15-17 June are three days."""
    segments = (
        _segment(11, 13),
        _segment(14, 17, _HALF, SickDayKind.INDEMNIFIED),
    )
    assert segment_units(segments, _WEEK) == (_ZERO, Decimal(3))


def test_the_days_of_work_count_their_hours() -> None:
    """By the hour, eight hours for Wednesday 10 June."""
    quota = DailyQuota(
        DailyDivisorMethod.BY_HOURLY, Decimal(160), Decimal(8), days_off=_OFF
    )
    assert segment_units((_segment(10, 12),), quota) == (Decimal(8),)


def test_the_weekly_rest_is_no_day_of_the_quota() -> None:
    """6-8 June, no day off stated: Saturday and Monday, not Sunday 7."""
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
    assert segment_units((_segment(6, 8),), quota) == (Decimal(2),)


def test_the_waiting_days_stay_within_the_divisor() -> None:
    """Three days of work in a month of two units are worth two."""
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(2), days_off=_OFF)
    assert segment_units((_segment(8, 10),), quota) == (Decimal(2),)
