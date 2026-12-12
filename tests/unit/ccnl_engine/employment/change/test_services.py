"""The employment in force on a date and the hours of a rateo."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.employment.change.services import (
    hours_ratio,
    in_force_on,
    rateo_scale,
    stretch_ratio,
)
from ccnl_engine.employment.fact.inputs import WeeklyHours
from ccnl_engine.employment.inputs import Employment, Permanent
from ccnl_engine.extra_month.models import ExtraMonthAccrual
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind, ExtraMonthSchedule


def _employment(hours: int | None) -> Employment:
    return Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Permanent(),
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(40)),
    )


_FULL, _HALF = _employment(40), _employment(20)
_TIMELINE = ((date.min, _FULL), (date(2026, 7, 1), _HALF))
_SCHEDULE = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="thirteenth",
    payment_month=12,
    accrual_window_start_month=1,
)


def _accrual(outside: frozenset[date]) -> ExtraMonthAccrual:
    return ExtraMonthAccrual.of(_SCHEDULE, 2026, non_accruing_days=outside)


def test_the_employment_in_force_on_a_day() -> None:
    """The latest entry dated on or before the day."""
    assert in_force_on(_TIMELINE, date(2026, 6, 30)) is _FULL
    assert in_force_on(_TIMELINE, date(2026, 7, 1)) is _HALF
    assert in_force_on(((date(2026, 7, 1), _HALF),), date(2026, 1, 1)) is _HALF


def test_the_hours_ratio() -> None:
    """Weekly over full-time hours, one when not stated."""
    assert hours_ratio(_HALF) == Decimal("0.5")
    assert hours_ratio(_employment(None)) == 1


def test_six_months_full_and_six_half_paid_at_half() -> None:
    """(6 x 1 + 6 x 0.5) / (12 x 0.5) = 1.5."""
    assert rateo_scale(_accrual, _TIMELINE, _HALF) == Decimal("1.5")


def test_the_same_months_paid_at_full() -> None:
    """(6 x 1 + 6 x 0.5) / (12 x 1) = 0.75."""
    assert rateo_scale(_accrual, _TIMELINE, _FULL) == Decimal("0.75")


def test_no_change_of_hours_or_nothing_accrued_is_one() -> None:
    """Same hours everywhere, or a window with nothing accrued."""
    assert rateo_scale(_accrual, ((date.min, _FULL),), _FULL) == 1
    window = _accrual(frozenset()).window
    every_day = frozenset(
        date.fromordinal(o)
        for o in range(window.start.toordinal(), window.end.toordinal() + 1)
    )

    def nothing(outside: frozenset[date]) -> ExtraMonthAccrual:
        return _accrual(every_day | outside)

    assert rateo_scale(nothing, _TIMELINE, _HALF) == 1


def test_a_scale_must_be_above_zero() -> None:
    """A rateo paid at no hours is a defect, not a value."""
    with pytest.raises(ValueError, match="scale"):
        replace(_accrual(frozenset()), scale=Decimal(0))


_HALF_RATIO = Decimal("0.5")


@pytest.mark.parametrize(
    ("first", "last", "full_days"),
    [
        (date(2026, 2, 1), date(2026, 2, 28), 14),
        (date(2028, 2, 1), date(2028, 2, 29), 14),
        (date(2026, 4, 1), date(2026, 4, 30), 15),
        (date(2026, 3, 1), date(2026, 3, 31), 15),
    ],
    ids=["28 days", "29 days", "30 days", "31 days"],
)
def test_a_month_weighs_each_stretch_by_its_days(
    first: date, last: date, full_days: int
) -> None:
    """Full time to half time after ``full_days`` days of the month."""
    change = first.replace(day=full_days + 1)
    days = (last - first).days + 1
    ratio = stretch_ratio(((date.min, Decimal(1)), (change, _HALF_RATIO)), first, last)

    assert ratio == (full_days + (days - full_days) * _HALF_RATIO) / days
    assert _HALF_RATIO < ratio < 1


def test_three_stretches_and_days_before_the_range() -> None:
    """A stretch ending before the range counts nothing; the others by days."""
    stretches = (
        (date.min, Decimal(1)),
        (date(2026, 3, 1), _HALF_RATIO),
        (date(2026, 3, 11), Decimal("0.75")),
        (date(2026, 3, 21), Decimal(1)),
    )
    ratio = stretch_ratio(stretches, date(2026, 3, 1), date(2026, 3, 30))

    assert ratio == (10 * _HALF_RATIO + 10 * Decimal("0.75") + 10) / 30


def test_an_empty_range_has_the_ratio_of_the_first_stretch() -> None:
    """No day to weigh: the first stretch's ratio, never a division by zero."""
    stretches = ((date.min, _HALF_RATIO), (date(2026, 3, 16), Decimal(1)))
    assert stretch_ratio(stretches, date(2026, 3, 2), date(2026, 3, 1)) == _HALF_RATIO
