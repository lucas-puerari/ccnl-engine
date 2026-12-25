"""The deduction of separate days of leave from the monthly pay."""

from __future__ import annotations

import calendar
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.calendar.holiday.loaders import load_national_holidays

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.rules import MonthPay

__all__ = ["deducted_days", "month_of_leave"]

_ZERO = Decimal(0)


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


def month_of_leave(pay: MonthPay, days: tuple[date, ...]) -> tuple[Decimal, Decimal]:
    """Return the units and the pay of ``days``, a whole month being the divisor.

    For a leave measured in months, whose working days of a month make the
    monthly pay whatever their number.  A weekday holiday is no working day: the
    month is whole without it.

    Returns:
        :func:`deducted_days` of ``days``, the divisor and the monthly pay when
        no other day of the month is payable.
    """
    if not days:
        return deducted_days(pay, days)
    first = days[0]
    last = calendar.monthrange(first.year, first.month)[1]
    away = {*days, *load_national_holidays().in_year(first.year)}
    month = (first.replace(day=n) for n in range(1, last + 1))
    left, _ = deducted_days(pay, tuple(day for day in month if day not in away))
    if left:
        return deducted_days(pay, days)
    part = pay.chain
    return pay.quota.divisor, part.base + part.seniority + part.absence_total
