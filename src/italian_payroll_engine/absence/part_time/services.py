"""Read the reported whole-day absences for the vertical-week pay convention."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.part_time.weeks import dates, equivalent_days
from italian_payroll_engine.employment.full_time.rules import (
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.term.rules import DailyQuota

_SPANS = (
    SicknessEpisode,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ExtraordinaryLeaveEvent,
    WorkInjuryEvent,
)


def with_equivalent_weeks(
    quota: DailyQuota | None, ctx: RunContext, employed: tuple[date, date] | None
) -> DailyQuota | None:
    """Attach the run's ordinary-pay allocation.

    Returns:
        The quota with its allocated dates, or the unchanged quota outside
        monthly vertical work.
    """
    pattern = ctx.request.work_pattern
    if (
        quota is None
        or employed is None
        or ctx.proration.hourly is not None
        or pattern is None
    ):
        return quota
    week = pattern.weekday_hours
    if (
        week is None
        or not is_vertical(pattern, ctx.request.full_time_week_days)
        or (pattern.months is None and part_time_ratio(ctx.request) is None)
    ):
        return quota
    first, last = employed
    # Do not let a roster change or a partial employment create a full month.
    start = first - timedelta(days=first.weekday())
    end = last + timedelta(days=6 - last.weekday())
    absent, protected = _spans(ctx.request.events, start, end)
    holidays = ctx.repo.load_national_holidays().between(start, end)
    roster = frozenset(i for i, hours in enumerate(week) if hours)
    allocation, equivalent = equivalent_days(
        quota,
        employed,
        roster,
        absent,
        holidays,
        protected,
        whole_month=not ctx.proration.partial,
    )
    return replace(quota, ordinary_days=allocation, equivalent_dates=equivalent)


def _spans(
    events: tuple[object, ...], start: date, end: date
) -> tuple[set[date], set[date]]:
    """Collect reported dates, retaining the accident day as protected pay.

    Overlapping whole-day claims are not combined by this convention.

    Returns:
        The reported deductible dates and paid accident dates, or two empty
        sets when reported spans overlap.
    """
    absent: set[date] = set()
    protected: set[date] = set()
    for event in events:
        if not isinstance(event, _SPANS):
            continue
        span = event.within(start, end)
        if span is None:
            continue
        held = set(dates(*span))
        if held & (absent | protected):
            return set(), set()
        if isinstance(event, WorkInjuryEvent) and event.injury_on in held:
            protected.add(event.injury_on)
            held.remove(event.injury_on)
        absent.update(held)
    return absent, protected
