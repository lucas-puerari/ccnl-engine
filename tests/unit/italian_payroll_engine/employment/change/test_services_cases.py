"""The employment in force on a day, and the stretches a month is paid by.

Commercio, March 2026: full time (40 hours) until the change, half time
(20 hours) from the change day.  A month splits into stretches only when a
change falls on its second day or later (art. 7 c. 1 D.Lgs. 81/2015).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.change.services import (
    in_force_on,
    month_segments,
    stretch_ratio,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.run.models import PayrollRun

_FULL_WEEK = WeeklyHours(Decimal(40))
_HALF_WEEK = WeeklyHours(Decimal(20))
_FULL = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    weekly_hours=_FULL_WEEK,
    full_time_weekly_hours=_FULL_WEEK,
)
_HALF = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    weekly_hours=_HALF_WEEK,
    full_time_weekly_hours=_FULL_WEEK,
)
_MARCH = PayrollRun.regular(year=2026, month=3)


def test_a_day_before_every_entry_has_the_first_employment() -> None:
    """Every date follows the day, so the first entry is the one in force."""
    timeline = ((date(2026, 7, 1), _HALF),)
    assert in_force_on(timeline, date(2026, 1, 1)) is _HALF


def test_a_change_in_a_later_month_does_not_split_this_run() -> None:
    """A change on 15 July leaves the March regular run unsplit: ``()``."""
    timeline = ((date(2026, 1, 1), _FULL), (date(2026, 7, 15), _HALF))
    assert month_segments(timeline, _MARCH) == ()


def test_a_change_on_the_first_day_does_not_split_the_month() -> None:
    """The terms of 1 March hold the whole month: one stretch, so ``()``."""
    timeline = ((date(2026, 1, 1), _FULL), (date(2026, 3, 1), _HALF))
    assert month_segments(timeline, _MARCH) == ()


def test_a_change_on_the_second_day_splits_the_month() -> None:
    """Full time on 1 March, half time from 2 March: two stretches."""
    timeline = ((date(2026, 1, 1), _FULL), (date(2026, 3, 2), _HALF))
    assert month_segments(timeline, _MARCH) == (
        MonthSegment(date(2026, 3, 1), "4", _FULL_WEEK),
        MonthSegment(date(2026, 3, 2), "4", _HALF_WEEK),
    )


def test_an_empty_range_ending_a_day_before_it_starts_has_no_division() -> None:
    """Zero days counted: the first stretch's ratio, not a division by zero."""
    stretches = ((date(2026, 1, 1), Decimal("0.5")), (date(2026, 3, 16), Decimal(1)))
    ratio = stretch_ratio(stretches, date(2026, 3, 2), date(2026, 3, 1))
    assert ratio == Decimal("0.5")
