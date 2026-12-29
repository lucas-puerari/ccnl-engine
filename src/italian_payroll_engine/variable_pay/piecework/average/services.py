"""The average piecework profit of each day away of a run."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.hourly_rules import hourly_ratio
from italian_payroll_engine.variable_pay.piecework.average.rules import (
    days_away,
    hours_within,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["piecework_by_day"]

_ZERO = Decimal(0)
_WEEK_DAYS = 5
_WEEKLY_HOURS = Decimal(40)


def _day_hours(ctx: RunContext, day: date) -> Decimal:
    """Return the hours the worker would have worked on ``day``.

    Returns:
        Those of the pattern stated, else the weekly hours over the days of the
        week, five from Monday unless six or another day of rest are stated.
    """
    request = ctx.request
    pattern = request.work_pattern
    if pattern is not None and pattern.weekday_hours is not None:
        return pattern.weekday_hours[day.weekday()]
    days = request.full_time_week_days or _WEEK_DAYS
    if (day.weekday() - request.weekly_rest_day.number - 1) % 7 >= days:
        return _ZERO
    return _weekly_hours(ctx) / days


def _weekly_hours(ctx: RunContext) -> Decimal:
    """Return the weekly hours of the worker.

    Returns:
        Those stated, else those of the CCNL divisor, else 40.
    """
    stated = ctx.request.weekly_hours or ctx.request.full_time_weekly_hours
    if stated is not None:
        return Decimal(stated.value)
    work = ctx.contract.ccnl.work_rules
    supplements = None if work is None else work.time_supplements
    week = None if supplements is None else supplements.hourly_divisor_weekly_hours
    return week or _WEEKLY_HOURS


def piecework_by_day(ctx: RunContext) -> Mapping[date, Decimal]:
    """Return the average profit of each day away in the month of the run.

    Returns:
        The hourly average for the hours of the day (:func:`hours_within`), not
        rounded; empty when the average is not stated or zero.
    """
    request, average = ctx.request, ctx.request.piecework_hourly_average
    if not average:
        return {}
    year, month = ctx.cp.year, ctx.cp.month
    end = calendar.monthrange(year, month)[1]
    hours = {
        day: _day_hours(ctx, day)
        for day in (date(year, month, n) for n in range(1, end + 1))
    }
    first, last = ctx.proration.span or (min(hours), max(hours))
    away = {
        day: hours[day] if taken is None else taken
        for event in request.events
        for day, taken in days_away(event).items()
        if first <= day <= last
    }
    contract = ctx.contract
    divisor = contract.ccnl.parameters.hourly_divisor.value_at(contract.tctx.competence)
    ratio = hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
    held = hours_within(away, sum(hours.values(), _ZERO), divisor * ratio)
    return {day: average * part for day, part in held.items()}
