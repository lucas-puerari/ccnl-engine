"""The units of the CCNL divisor the sick days of a month count."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.week.rules import (
    dates,
    deduction_bounds,
    inferred_days,
)
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.pay.month.rules import month_quota

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.term.rules import DailyQuota

__all__ = ["ordinary_segment_pay", "segment_units"]

_ZERO = Decimal(0)


def segment_units(
    segments: tuple[SickDaySegment, ...], quota: DailyQuota, *, unpaid: bool = False
) -> tuple[Decimal, ...]:
    """Return the payable units of each segment under the CCNL divisor.

    Days are counted as the CCNL counts a partial month
    (:func:`~italian_payroll_engine.compensation.proration.rules.payable_days`), from
    the
    first sick day; hours for ``by_hourly``.  The running total never
    exceeds the divisor: a month of sickness is worth one monthly pay.  A
    waiting day the CCNL does not pay whole (none, for a worker its sick pay
    leaves out: ``unpaid``) counts for nothing on one of the
    :attr:`~italian_payroll_engine.sickness.term.rules.DailyQuota.days_off`.

    Returns:
        One unit count per segment, in segment order.
    """
    if not segments:
        return ()
    start = segments[0].first
    per_day = quota.daily_hours or Decimal(1)

    def cumulative(last: date) -> Decimal:
        if last < start:
            return _ZERO
        days = payable_days(quota.method, start, last, quota.rest_day)
        return min(Decimal(days) * per_day, quota.divisor)

    def units(segment: SickDaySegment) -> Decimal:
        before = segment.first - timedelta(days=1)
        whole = cumulative(segment.last) - cumulative(before)
        waiting = segment.kind is SickDayKind.CARENZA
        if not quota.days_off or not waiting:
            return whole
        if segment.worker_rate >= 1 and not unpaid:
            return whole
        return min(whole, _worked_days(segment, quota) * per_day)

    return tuple(units(s) for s in segments)


def ordinary_segment_pay(
    segment: SickDaySegment,
    quota: DailyQuota,
    chain: MonthlyPayChain,
    usual: Decimal,
    *,
    unpaid: bool = False,
) -> Decimal:
    """Measure the ordinary pay without reclassifying the sick days.

    Returns:
        The pay of the allocated units, or the usual pay outside the rule.
    """
    if segment.first not in quota.ordinary_days:
        return usual
    off: frozenset[date] = frozenset()
    if segment.kind is SickDayKind.CARENZA and (segment.worker_rate < 1 or unpaid):
        off = inferred_days(quota.ordinary_days, segment.first, segment.last)
        off |= {
            day
            for day in dates(segment.first, segment.last)
            if day.weekday() in quota.days_off
        }
    before, through = deduction_bounds(
        quota.ordinary_days, segment.first, segment.last, off
    )
    return month_quota(chain, through, quota.divisor) - month_quota(
        chain, before, quota.divisor
    )


def _worked_days(segment: SickDaySegment, quota: DailyQuota) -> int:
    """Count the days of ``segment`` the quota is of, less the days off.

    Returns:
        Its payable days that are no ``days_off`` of the worker.
    """
    length = (segment.last - segment.first).days + 1
    days = (segment.first + timedelta(days=step) for step in range(length))
    return sum(
        payable_days(quota.method, day, day, quota.rest_day)
        for day in days
        if day.weekday() not in quota.days_off
    )
