"""Clip the aggregate hours and days before any consumer sees an absence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, WorkPattern
from italian_payroll_engine.period.context.request.absence.services import (
    with_employed_absences,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_CCNL = "sanita-privata-aiop-aris"
_FIRST = date(2026, 3, 11)
_LAST = date(2026, 3, 20)
_END = date(2026, 3, 16)


def _clip(
    event: AbsenceEvent,
    end: date | None,
    *,
    week: int | None = None,
    pattern: WorkPattern | None = None,
    without_rules: bool = False,
) -> tuple[object, ...]:
    """Build the request and normalize it with the contract's absence rules.

    Returns:
        The events of the clipped request.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        ccnl_id=_CCNL,
        level_code="A",
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        events=(event,),
        employment_period=EmploymentPeriod(date(2026, 1, 1), end),
        full_time_week_days=week,
        work_pattern=pattern,
    )
    ccnl = load_ccnl(_CCNL)
    if without_rules:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    return with_employed_absences(request, ccnl).events


@pytest.mark.parametrize("end", [None, _LAST, date(2026, 3, 21)])
def test_unchanged_when_the_whole_absence_is_employed(end: date | None) -> None:
    """Keep the original event, including hours and days at equality."""
    event = AbsenceEvent(_FIRST, Decimal(54), end_date=_LAST, working_days=9)
    assert _clip(event, end)[0] is event


@pytest.mark.parametrize(
    ("end", "hours", "days"),
    [
        (date(2026, 3, 15), 24, 4),
        (_END, 30, 5),
        (date(2026, 3, 19), 48, 8),
    ],
)
def test_six_day_divisor_clips_both_quantities(
    end: date, hours: int, days: int
) -> None:
    """Only the payable days, including the end itself, contribute."""
    event = AbsenceEvent(_FIRST, Decimal(54), end_date=_LAST, working_days=9)
    assert _clip(event, end) == (
        AbsenceEvent(_FIRST, Decimal(hours), end_date=end, working_days=days),
    )


@pytest.mark.parametrize(("week", "expected"), [(None, 30), (5, 27), (6, 30)])
def test_hours_follow_the_stated_week_or_the_divisor(
    week: int | None, expected: int
) -> None:
    """The ten dates include nine six-day quotas or eight five-day shifts."""
    event = AbsenceEvent(_FIRST, Decimal(54), hourly_rate=Decimal(10), end_date=_LAST)
    assert _clip(event, _END, week=week) == (
        AbsenceEvent(_FIRST, Decimal(expected), hourly_rate=Decimal(10), end_date=_END),
    )


def test_pattern_weights_hours_by_the_scheduled_shift() -> None:
    """Wednesday 4, Friday 8 and Monday 6 of 30 scheduled hours."""
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (6, 0, 4, 0, 8, 0, 0))))
    event = AbsenceEvent(_FIRST, Decimal(15), end_date=_LAST)
    assert _clip(event, _END, pattern=pattern) == (
        AbsenceEvent(_FIRST, Decimal(9), end_date=_END),
    )


def test_a_span_off_the_schedule_uses_calendar_days() -> None:
    """An event entirely on rest dates still states real missed hours."""
    saturday, sunday = date(2026, 3, 14), date(2026, 3, 15)
    event = AbsenceEvent(saturday, Decimal(2), end_date=sunday)
    assert _clip(event, saturday, week=5) == (
        AbsenceEvent(saturday, Decimal(1), end_date=saturday),
    )


def test_no_scheduled_hours_survive_the_end() -> None:
    """Saturday and Sunday precede all scheduled hours of the range."""
    event = AbsenceEvent(date(2026, 3, 14), Decimal(8), end_date=_END)
    assert _clip(event, date(2026, 3, 15), week=5) == ()


def test_without_an_absence_rule_the_default_week_is_six_days() -> None:
    """The normal fallback still keeps only five of the nine days."""
    event = AbsenceEvent(_FIRST, Decimal(54), end_date=_LAST, working_days=9)
    assert _clip(event, _END, without_rules=True) == (
        AbsenceEvent(_FIRST, Decimal(30), end_date=_END, working_days=5),
    )
