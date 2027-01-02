"""Clip the aggregate hours and days before any consumer sees an absence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.rest_day.inputs import Weekday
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


def _request(
    event: AbsenceEvent,
    end: date | None,
    *,
    week: int | None = None,
    pattern: WorkPattern | None = None,
    rest: Weekday = Weekday.SUNDAY,
    ccnl_id: str = _CCNL,
    level: str = "A",
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        ccnl_id=ccnl_id,
        level_code=level,
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        events=(event,),
        employment_period=EmploymentPeriod(date(2026, 1, 1), end),
        full_time_week_days=week,
        work_pattern=pattern,
        weekly_rest_day=rest,
    )


def _clip(
    event: AbsenceEvent,
    end: date | None,
    *,
    week: int | None = None,
    pattern: WorkPattern | None = None,
    without_rules: bool = False,
    rest: Weekday = Weekday.SUNDAY,
    ccnl_id: str = _CCNL,
    level: str = "A",
) -> tuple[object, ...]:
    """Build the request and normalize it with the contract's absence rules.

    Returns:
        The events of the clipped request.
    """
    request = _request(
        event,
        end,
        week=week,
        pattern=pattern,
        rest=rest,
        ccnl_id=ccnl_id,
        level=level,
    )
    ccnl = load_ccnl(ccnl_id)
    if without_rules:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    return with_employed_absences(request, ccnl).events


def test_a_request_without_anything_to_clip_is_returned_as_it_is() -> None:
    """No copy is made of a request whose absences are all employed."""
    request = _request(AbsenceEvent(_FIRST, Decimal(8)), _END)
    assert with_employed_absences(request, load_ccnl(_CCNL)) is request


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


@pytest.mark.parametrize(
    ("week", "hours", "days", "kept_hours", "kept_days"),
    [
        # Twenty-seconds: three of eight Mondays to Fridays.
        (None, 40, 8, 15, 3),
        # A stated week of six days counts the Saturday: four of nine.
        (6, 54, 9, 24, 4),
    ],
)
def test_the_divisor_of_the_contract_and_of_the_week_picks_the_days(
    week: int | None, hours: int, days: int, kept_hours: int, kept_days: int
) -> None:
    """A contract on twenty-seconds counts Mondays to Fridays."""
    event = AbsenceEvent(_FIRST, Decimal(hours), end_date=_LAST, working_days=days)
    level = load_ccnl("logistica-trasporto-confetra").levels[0].code
    saturday = date(2026, 3, 14)
    assert _clip(
        event,
        saturday,
        week=week,
        ccnl_id="logistica-trasporto-confetra",
        level=level,
    ) == (
        AbsenceEvent(
            _FIRST, Decimal(kept_hours), end_date=saturday, working_days=kept_days
        ),
    )


def test_the_weekly_rest_day_is_not_payable() -> None:
    """Resting on Friday, five of the eight payable days precede the end."""
    event = AbsenceEvent(_FIRST, Decimal(48), end_date=_LAST, working_days=8)
    assert _clip(event, _END, rest=Weekday.FRIDAY) == (
        AbsenceEvent(_FIRST, Decimal(30), end_date=_END, working_days=5),
    )


def test_half_a_day_rounds_up() -> None:
    """One day over two dates, one of them employed, is still one day."""
    event = AbsenceEvent(_FIRST, Decimal(8), end_date=date(2026, 3, 12), working_days=1)
    assert _clip(event, _FIRST) == (
        AbsenceEvent(_FIRST, Decimal(4), end_date=_FIRST, working_days=1),
    )


@pytest.mark.parametrize(
    ("first", "end", "last", "pattern", "week", "hours", "kept"),
    [
        # Saturday and Sunday of a five-day week: one date of two.
        (14, 14, 15, None, 5, 2, 1),
        # Tuesday to Friday of a Monday pattern: two dates of four.
        (10, 11, 13, (8, 0, 0, 0, 0, 0, 0), None, 8, 4),
    ],
)
def test_a_span_off_the_schedule_shares_hours_by_date(
    first: int,
    end: int,
    last: int,
    pattern: tuple[int, ...] | None,
    week: int | None,
    hours: int,
    kept: int,
) -> None:
    """An event entirely on unscheduled dates still states real missed hours."""
    start, ended, reported = (date(2026, 3, day) for day in (first, end, last))
    event = AbsenceEvent(start, Decimal(hours), end_date=reported)
    shifts = (
        None
        if pattern is None
        else WorkPattern(weekday_hours=tuple(map(Decimal, pattern)))
    )
    assert _clip(event, ended, week=week, pattern=shifts) == (
        AbsenceEvent(start, Decimal(kept), end_date=ended),
    )
