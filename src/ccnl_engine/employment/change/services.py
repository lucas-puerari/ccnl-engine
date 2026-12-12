"""The employment in force on a run, and the hours its ratei were accrued at.

A change of level or category prices the months from its date; the extra
months are paid on the pay in force when they are paid ("retribuzione in
atto", e.g. Commercio Art. 221, Turismo art. 161), so a promotion raises
the whole rateo.  A change of hours does not: a worker who moved from full
time to part time accrued the months before at full time, so the rateo of
each stretch of the window is paid at its own hours (D.Lgs. 81/2015 art. 7
c. 1, the part-time worker's pay proportional to the hours worked).

A month the hours change inside accrues its rateo once, on the whole month
and its own threshold, and weighs it by the hours of each stretch over its
calendar days (:func:`stretch_ratio`): the year plans and the state record
the same weight, so a plan resumed from the state pays what the plan run
without a break pays.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.change.rules import MonthSegment
from ccnl_engine.extra_month.days import absence_days
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.employment.inputs import Employment
    from ccnl_engine.extra_month.models import ExtraMonthAccrual
    from ccnl_engine.run.models import PayrollRun

__all__ = [
    "hours_ratio",
    "in_force_on",
    "month_segments",
    "rateo_scale",
    "stretch_ratio",
    "terms_day",
]

#: The employment from each date: the first entry is the employment of the
#: plan, dated by the first day it can apply to.
type Timeline = tuple[tuple[date, Employment], ...]

_ONE = Decimal(1)


def in_force_on(timeline: Timeline, day: date) -> Employment:
    """Return the employment of ``timeline`` in force on ``day``.

    Returns:
        The employment of the latest entry dated on or before ``day``, the
        first entry when every date follows it.
    """
    current = timeline[0][1]
    for start, employment in timeline:
        if start <= day:
            current = employment
    return current


def terms_day(run: PayrollRun, paid_on: date) -> date:
    """Return the day whose terms a run pays.

    A regular or termination run pays its month at the terms of its last
    day, whose promotion inside the month splits it
    (:mod:`~ccnl_engine.compensation.change.rules`).  A quattordicesima
    pays the retribuzione in atto on the last day of its month even when
    paid earlier: the Commercio one of June takes the pay in force on 30
    June (art. 221), so an advance on 18 June keeps a promotion of 25 June
    that the plan already states.  A tredicesima pays the retribuzione in
    atto when it is paid, no later than the last day of its month: paid on
    18 December, the pay of that day.

    Returns:
        The last day of the month of ``run``, or ``paid_on`` for a
        tredicesima paid before it.
    """
    last = date(run.year, run.month, calendar.monthrange(run.year, run.month)[1])
    if run.run_kind in {RunKind.REGULAR, RunKind.TERMINATION, RunKind.FOURTEENTH}:
        return last
    return min(last, paid_on)


def hours_ratio(employment: Employment) -> Decimal:
    """Return the part-time ratio of ``employment``.

    Returns:
        The weekly hours over the full-time hours, ``1`` when either is not
        stated.
    """
    hours, full = employment.weekly_hours, employment.full_time_weekly_hours
    if hours is None or full is None:
        return _ONE
    return hours.value / full.value


def stretch_ratio(
    stretches: tuple[tuple[date, Decimal], ...], first: date, last: date
) -> Decimal:
    """Return the part-time ratio of the days ``first`` to ``last``.

    Args:
        stretches: The ratio in force from each date, in date order; the
            first applies to every day before the second.
        first: First day counted.
        last: Last day counted.

    Returns:
        The ratio of each stretch times its days in the range, over the days
        of the range; the ratio of the first stretch for an empty range.
    """
    days = (last - first).days + 1
    if days <= 0:
        return stretches[0][1]
    weighted = Decimal(0)
    for i, (start, ratio) in enumerate(stretches):
        end = (
            stretches[i + 1][0] - timedelta(days=1) if i + 1 < len(stretches) else last
        )
        overlap = (min(end, last) - max(start, first)).days + 1
        weighted += Decimal(max(overlap, 0)) * ratio
    return weighted / Decimal(days)


def rateo_scale(
    accrual: Callable[[frozenset[date]], ExtraMonthAccrual],
    timeline: Timeline,
    paid_with: Employment,
    prior: tuple[date, Decimal] | None = None,
) -> Decimal:
    """Return the factor that pays each stretch of a rateo at its own hours.

    Args:
        accrual: The rateo of the window with the given days not accruing.
        timeline: The employment from each date.
        paid_with: The employment of the run that pays the rateo.
        prior: The last day before the year and the hours-weighted ratei of
            the window up to it, recorded in the state
            (:attr:`~ccnl_engine.extra_month.balance.models.ExtraMonthWindow.weighted`);
            ``None`` counts those months at the hours of the first stretch.

    Returns:
        The months accrued at each stretch, times its ratio, plus each month
        split by a change times the ratio of its days (:func:`stretch_ratio`),
        plus the prior weight, over the months accrued times the ratio of
        ``paid_with``; ``1`` when the hours do not change or nothing accrues.
    """
    paid = hours_ratio(paid_with)
    if prior is None and all(hours_ratio(e) == paid for _, e in timeline):
        return _ONE
    whole = accrual(frozenset())
    if not whole.accrued:
        return _ONE
    window = whole.window
    weighted = Decimal(0)
    before: frozenset[date] = frozenset()
    if prior is not None and prior[0] >= window.start:
        before = absence_days(window.start, prior[0])
        weighted = prior[1]
    # A month the employment ends in counts its days up to the last one.
    last = window.end if whole.ended_on is None else min(window.end, whole.ended_on)
    split = _split_months(timeline, (window.start, last), prior)
    split_days = frozenset(
        d for first, last in split for d in absence_days(first, last)
    )
    for i, (start, employment) in enumerate(timeline):
        end = timeline[i + 1][0] - timedelta(days=1) if i + 1 < len(timeline) else None
        outside: frozenset[date] = frozenset()
        if start > window.start:
            outside = absence_days(window.start, start - timedelta(days=1))
        if end is not None:
            outside |= absence_days(end + timedelta(days=1), window.end)
        accrued = accrual(outside | before | split_days).accrued
        weighted += accrued * hours_ratio(employment)
    ratios = tuple((start, hours_ratio(e)) for start, e in timeline)
    for first, last in split:
        others = absence_days(window.start, first - timedelta(days=1))
        others |= absence_days(last + timedelta(days=1), window.end)
        accrued = accrual(others | before).accrued
        weighted += accrued * stretch_ratio(ratios, first, last)
    return weighted / (whole.accrued * paid)


def _split_months(
    timeline: Timeline, window: tuple[date, date], prior: tuple[date, Decimal] | None
) -> tuple[tuple[date, date], ...]:
    """Return the days of the window of each month a change splits.

    Returns:
        The first and last day of the window in each month that a change
        dated after its first day falls in, after the prior weight's last
        day, in date order.
    """
    start, end = window
    after = start if prior is None else max(start, prior[0] + timedelta(days=1))
    months = sorted({
        (day.year, day.month)
        for day, _ in timeline[1:]
        if day.day > 1 and after <= day <= end
    })
    return tuple(
        (
            max(date(year, month, 1), after),
            min(date(year, month, calendar.monthrange(year, month)[1]), end),
        )
        for year, month in months
    )


def month_segments(timeline: Timeline, run: PayrollRun) -> tuple[MonthSegment, ...]:
    """Return the terms of each stretch of the month of ``run``, if they change.

    A regular or termination run whose month holds a change on a day other
    than the first is paid by stretches: the terms in force on the first
    day, then those of each change, in day order.

    Returns:
        The segments, ``()`` for an extra-month run or a month whose terms
        hold from its first day to its last.
    """
    if run.run_kind not in {RunKind.REGULAR, RunKind.TERMINATION}:
        return ()
    first = date(run.year, run.month, 1)
    starts = [
        day
        for day, _ in timeline
        if (day.year, day.month) == (run.year, run.month) and day.day > 1
    ]
    if not starts:
        return ()
    return tuple(
        MonthSegment(
            day,
            in_force_on(timeline, day).level_code,
            in_force_on(timeline, day).weekly_hours,
        )
        for day in (first, *starts)
    )
