"""The most days and hours the minimum of a month can be counted on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.minimum_base.day.rules import (
    span_dates,
    working_days,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.contribution.minimum_base.models import (
        MinimumBaseRule,
        MonthPosition,
    )

__all__ = ["bound_days", "month_bound", "month_hours"]

#: Most days of a six-day week a calendar month holds (31 days from Monday).
MOST_MONTH_DAYS = 27


def bound_days(rule: MinimumBaseRule, position: MonthPosition) -> int:
    """Return the most days the minimum of the month can be counted on.

    A fully paid month counts the sourced monthly days.  Without them the
    count is not known, even on a shorter normal week: INPS counts the days
    of a six-day week also when the hours are spread on five, so the bound
    is the most days of a six-day week a calendar month holds (27).  A
    partly employed month counts no more than the days of a six-day week in
    its employed span, or the stated scheduled days for a full-time public
    worker.  The month of a worker paid the hours of the calendar
    counts the days of a six-day week it holds, 24 to 27: "per ciascuna
    settimana, il numero delle giornate per le quali è stabilita
    contrattualmente la corresponsione della retribuzione" (UniEmens technical
    document 4.33, p. 55, ``<GiorniRetribuiti>``).

    Returns:
        The days the highest minimum of the month is counted on.
    """
    if position.scheduled_days is not None and position.part_time is None:
        return position.scheduled_days
    most = rule.monthly_days or MOST_MONTH_DAYS
    span = position.span
    if span is None:
        return most
    days = working_days(span_dates(span))
    return days if position.counted_hours is not None else min(most, days)


def month_hours(rule: MinimumBaseRule, position: MonthPosition) -> Decimal:
    """Return the hours of a part time in the month, its absences included.

    Returns:
        The hours the calendar gives a worker paid by the hour, his absences
        left out; else the weekly ones over the days of the month.
    """
    if position.counted_hours is not None:
        return position.counted_hours
    weekly = present(position.weekly_hours)
    return weekly * bound_days(rule, position) / rule.week_days


def month_bound(rule: MinimumBaseRule, position: MonthPosition) -> Decimal:
    """Return the highest minimum the month of the run can have.

    Full time: the daily minimum times the most days of the month.  Part
    time: the hourly minimum (as published, or the daily minimum over the
    full-time hours times the days of the normal week when none is) times
    the contracted hours of those days plus the paid supplementary hours.

    Returns:
        The bound, rounded to the cent.
    """
    daily = rule.daily_for(position.category)
    part_time = position.part_time
    if part_time is None:
        return money(daily * bound_days(rule, position))
    _, full = part_time
    published = (
        rule.hourly_for(full) if rule.publishes_hourly_for(position.category) else None
    )
    hourly = published or daily * rule.week_days / full
    return money(hourly * (month_hours(rule, position) + position.supplementary_hours))
