"""The deduction of separate days of leave from the monthly pay."""

from __future__ import annotations

import calendar
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.rules import MonthPay

__all__ = ["deducted_days", "month_of_leave", "part_month_of_leave"]

_ZERO = Decimal(0)
_FRIDAY, _SATURDAY = 4, 5


def deducted_days(pay: MonthPay, days: tuple[date, ...]) -> tuple[Decimal, Decimal]:
    """Return the payable units of ``days`` and their pay.

    Each day is deducted at the CCNL daily quota (a day the CCNL does not
    pay, such as a Sunday, is none), never more than the divisor.

    Returns:
        ``(units, pay)``: the units and the quota of the chain for them,
        rounded once.
    """
    units = sum((pay.deducted(day, day)[0] for day in days), _ZERO)
    units = min(units, pay.quota.divisor)
    part = pay.chain.prorated(units, pay.quota.divisor)
    return units, part.base + part.seniority + part.absence_total


def _saturdays(away: set[date]) -> set[date]:
    """Return the Saturdays between a Friday and a Monday of ``away``.

    Returns:
        The Saturdays a leave holds in a five-day week.
    """
    after = {day + timedelta(days=1) for day in away if day.weekday() == _FRIDAY}
    return {day for day in after if day + timedelta(days=2) in away}


def month_of_leave(pay: MonthPay, days: tuple[date, ...]) -> tuple[Decimal, Decimal]:
    """Return the units and the pay of ``days``, a whole month being the divisor.

    For a leave measured in months, whose working days of a month make the
    monthly pay whatever their number.  A weekday holiday is no working day: the
    month is whole without it.  Nor is the Saturday of a five-day week, which a
    quota by the 26th counts all the same: the month is whole without it, and in
    a part of a month those inside the leave are deducted with it.

    Returns:
        :func:`deducted_days` of ``days`` and of those Saturdays, the divisor and
        the monthly pay when no other day of the month is payable.
    """
    if not days:
        return deducted_days(pay, days)
    first = days[0]
    last = calendar.monthrange(first.year, first.month)[1]
    away = {*days, *load_national_holidays().in_year(first.year)}
    six = any(day.weekday() == _SATURDAY for day in days)
    month = (first.replace(day=n) for n in range(1, last + 1))
    others = (d for d in month if d not in away and (six or d.weekday() != _SATURDAY))
    left, _ = deducted_days(pay, tuple(others))
    if left:
        return deducted_days(pay, (*days, *(() if six else _saturdays(away))))
    part = pay.chain
    return pay.quota.divisor, part.base + part.seniority + part.absence_total


def part_month_of_leave(
    pay: MonthPay, days: tuple[date, ...], *, others: tuple[date, ...]
) -> tuple[Decimal, Decimal]:
    """Return the units and the pay of ``days`` in a month shared with ``others``.

    For the month in which the days of INPS end and those of a leave measured in
    months begin.  INPS pays its working days one by one, so ``others`` are
    counted as they are; the Saturdays inside the rest are counted with it, as in
    :func:`month_of_leave`, as many as the month has room for.

    Returns:
        :func:`deducted_days` of ``days`` and of those Saturdays.
    """
    if any(day.weekday() == _SATURDAY for day in (*days, *others)):
        return deducted_days(pay, days)
    room = int(pay.quota.divisor - deducted_days(pay, tuple({*days, *others}))[0])
    inside = sorted(_saturdays(set(days) - set(others)))[:room]
    return deducted_days(pay, (*days, *inside))
