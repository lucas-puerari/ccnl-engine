"""Minimum INPS base of the run of a context.

The rule and its reading are in
:mod:`~italian_payroll_engine.contribution.minimum_base.rules`; this module reads from
the run what it pays of its month.  A run whose base is below a minimum the
bundle cannot fix computes its contributions on the actual base, and its
INPS decisions and an incomplete issue
(:mod:`~italian_payroll_engine.contribution.minimum_base.notice.services`) say that they
are undetermined.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.contribution.minimum_base.day.rules import span_dates
from italian_payroll_engine.contribution.minimum_base.day.services import (
    run_absent_time,
)
from italian_payroll_engine.contribution.minimum_base.models import MonthPosition
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import resolve_minimum_base
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.event.facade import (
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SickLeaveEvent,
    SicknessEpisode,
    WageSupportEvent,
    WeatherStopEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.minimum_base.results import MinimumBase
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_minimum_base"]

#: Kinds of run that may post the monthly pay of their month.
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Events whose days somebody else than the month's pay may pay.
_SUSPENSIONS = (
    SickLeaveEvent,
    SicknessEpisode,
    MaternityLeaveEvent,
    DisabilityPermitEvent,
    NursingRestEvent,
    HourlyParentalLeaveEvent,
    ExtraordinaryLeaveEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    GenderViolenceLeaveEvent,
    MilitaryRecallEvent,
    WageSupportEvent,
    WeatherStopEvent,
    WorkInjuryEvent,
)


def _hours(fact: WeeklyHours | None) -> Decimal | None:
    return None if fact is None else fact.value


def _month_span(ctx: RunContext) -> tuple[date, date]:
    """Return the first and the last day the run pays of its month.

    Returns:
        The calendar month, or the employed days of a month begun or ended;
        an exit in the probation is paid past its last day.
    """
    span = ctx.proration.span
    if span is not None:
        return span[0], ctx.proration.paid_until or span[1]
    year, month = ctx.cp.year, ctx.cp.month
    return (
        date(year, month, 1),
        date(year, month, calendar.monthrange(year, month)[1]),
    )


def _indemnified(ctx: RunContext) -> bool:
    """Return whether every employed day of the month has figurative cover.

    Returns:
        ``True`` when a maternity leave, a parental leave (art. 35 cc. 1-2
        D.Lgs. 151/2001: its days are covered by figurative contributions,
        indemnified or not), an extraordinary leave (art. 42 c. 5-ter), or
        the inability after a work injury of an earlier day, spans the
        employed days of the month.
    """
    first, last = _month_span(ctx)
    for event in ctx.request.events:
        if isinstance(
            event, (MaternityLeaveEvent, ParentalLeaveEvent, ExtraordinaryLeaveEvent)
        ):
            start = event.started_on
        elif isinstance(event, WorkInjuryEvent):
            start = event.injury_on + timedelta(days=1)
        else:
            continue
        if start <= first and event.ended_on >= last:
            return True
    return False


def _unread(
    ctx: RunContext, suspensions: int, covers: tuple[DayCover, ...]
) -> MinimumBaseReason | None:
    """Return why the days the run pays cannot be counted.

    Args:
        ctx: Context of the run.
        suspensions: Sicknesses and insured leaves of the run.
        covers: Who pays the days of those the engine paid.

    Returns:
        ``None`` when the employer pays the days of each: they are days paid.
        A sick pay the caller states does not say who pays the days, and a
        month whose pay the CCNL does not let fix has no pay to raise.
    """
    if ctx.proration.missing:
        return MinimumBaseReason.MONTH_PAY_UNKNOWN
    if DayCover.NOBODY in covers:
        return MinimumBaseReason.DAYS_PAID_BY_NOBODY
    return MinimumBaseReason.ABSENCE_IN_MONTH if len(covers) < suspensions else None


def _scheduled_days(ctx: RunContext, span: tuple[date, date]) -> int | None:
    """Count the explicitly scheduled days of a partial month.

    Returns:
        The scheduled days, or ``None`` if the worker has no weekday pattern.
    """
    pattern = ctx.request.work_pattern
    if pattern is None or pattern.weekday_hours is None:
        return None
    hours = pattern.weekday_hours
    return sum(hours[day.weekday()] > 0 for day in span_dates(span))


def _position(
    ctx: RunContext, totals: _EventTotals, *, use_schedule: bool = False
) -> MonthPosition:
    """Return what the run of ``ctx`` pays of its month.

    Returns:
        The position of the run: whether it posts the monthly pay of a
        fully employed month, and the worker facts the minimum reads.
    """
    request, proration = ctx.request, ctx.proration
    suspensions = sum(isinstance(e, _SUSPENSIONS) for e in request.events)
    span = _month_span(ctx)
    hourly = proration.hourly
    counted = None if hourly is None else hourly.counted_hours
    scheduled = (
        _scheduled_days(ctx, span)
        if use_schedule and proration.span is not None
        else None
    )
    return MonthPosition(
        month_pay=ctx.regular_gross,
        adds_to_month=(
            ctx.run_kind not in _PAYING_KINDS or proration.posted_by is not None
        ),
        extra_month=ctx.run_kind in _EXTRA_MONTHS,
        span=None if proration.span is None and counted is None else span,
        scheduled_days=scheduled,
        absent=run_absent_time(ctx, span, exact_days=scheduled is not None),
        suspended=bool(suspensions),
        benefit=DayCover.INSURER in totals.covers,
        unread=_unread(ctx, suspensions, totals.covers),
        end_pay=totals.end_inps_base,
        hourly=hourly is not None and counted is None,
        counted_hours=counted,
        supplementary_hours=totals.paid_supplementary_hours,
        by_days=hourly is not None and hourly.by_piece,
        presence_days=request.presence_days,
        apprentice=isinstance(request.contract_type, Apprentice),
        category=ctx.worker_category,
        weekly_hours=_hours(request.weekly_hours),
        full_time_weekly_hours=_hours(request.full_time_weekly_hours),
        worked=not proration.idle and not (hourly is not None and hourly.nothing_due),
        indemnified=_indemnified(ctx),
    )


def run_minimum_base(ctx: RunContext, totals: _EventTotals) -> MinimumBase | None:
    """Return the minimum INPS base of the run of ``ctx``.

    Args:
        ctx: Context of the run.
        totals: Totals of the events of the run.

    Returns:
        The minimum of the pay chain and events of the run, ``None`` when
        its INPS rules carry no minimum (domestic work).
    """
    inps = ctx.contract.year_rules.inps
    if inps is None or inps.minimum_base is None:
        return None
    return resolve_minimum_base(
        inps.minimum_base,
        ctx.monthly_gross + totals.inps_base,
        _position(ctx, totals, use_schedule=inps.minimum_base.monthly_days is None),
    )
