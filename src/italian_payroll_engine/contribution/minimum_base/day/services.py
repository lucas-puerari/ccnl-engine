"""The unpaid time of the month of a run, for its INPS minimum."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.paid.models import paid_share
from italian_payroll_engine.compensation.entry.absences.rules import daily_hours
from italian_payroll_engine.contribution.minimum_base.day.models import NO_ABSENCE
from italian_payroll_engine.contribution.minimum_base.day.rules import (
    WorkedWeek,
    absent_time,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.paid.models import AbsenceReason
    from italian_payroll_engine.contribution.minimum_base.day.models import AbsentTime
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_absent_time"]

_WEEK_DAYS = 5


def _worked_week(ctx: RunContext, on: date) -> WorkedWeek:
    """Return the working days of the worker, at the hours in force ``on``.

    Returns:
        The days of ``Employment.work_pattern``; else the first five or
        ``full_time_week_days`` days, all of the same hours.
    """
    request = ctx.request
    pattern = request.work_pattern
    stated = None if pattern is None else pattern.weekday_hours
    if stated is not None:
        hours = {day: value for day, value in enumerate(stated) if value}
        return WorkedWeek(hours, stated=True)
    each = daily_hours(request, ctx.contract.ccnl, ctx.contract.level, on)
    days = request.full_time_week_days
    return WorkedWeek(
        dict.fromkeys(range(days or _WEEK_DAYS), each), stated=days is not None
    )


def _fully_paid(event: AbsenceEvent, reasons: tuple[AbsenceReason, ...]) -> bool:
    """Check whether a named leave preserves the entire contributable wage.

    Returns:
        Whether the current share is one and applies to the whole wage.
    """
    share = paid_share(reasons, event.reason, event.event_date)
    return share is not None and share.share == 1 and share.base is None


def run_absent_time(
    ctx: RunContext, span: tuple[date, date], *, exact_days: bool = False
) -> AbsentTime:
    """Return the time the unpaid absences of the run leave without pay.

    Args:
        ctx: Context of the run.
        span: First and last employed day of the month.
        exact_days: Use scheduled days instead of the six-day convention.

    Returns:
        The days and the hours, not known for an absence of a reason the
        CCNL pays in part.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.absence_rules
    reasons = () if rules is None else rules.reasons
    absences = [
        event
        for event in ctx.request.events
        if isinstance(event, AbsenceEvent) and not _fully_paid(event, reasons)
    ]
    if not absences:
        return NO_ABSENCE
    paid = frozenset(r.reason for r in reasons if r.shares)
    week = replace(_worked_week(ctx, span[0]), exact_days=exact_days)
    return absent_time(absences, span, week, paid)
