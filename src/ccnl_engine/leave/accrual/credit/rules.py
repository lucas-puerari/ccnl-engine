"""The share of a twelfth a month of service credits under a month rule."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.extra_month.cumulated.rules import cumulated_rateos
from ccnl_engine.leave.types import MonthCredit

if TYPE_CHECKING:
    from ccnl_engine.leave.accrual.models import MonthService

__all__ = ["TWENTY_SIX", "month_credit"]

#: Working days of a month counted in twenty-sixths.
TWENTY_SIX = 26
#: The month rules that sum the days of the fractions of the year.
_CUMULATING = frozenset({MonthCredit.CUMULATED, MonthCredit.TWENTY_SIXTHS_OR_CUMULATED})


def month_credit(
    rule: MonthCredit | None, service: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Return the months the month credits, whether exact, and the days summed.

    Returns:
        ``(months, exact, fraction_days)``: a whole month always credits
        one; a month fraction follows ``rule``, nothing, inexactly, without
        one; under a cumulating rule its days add to the ``before`` days of
        the fractions of the year and credit the rateos the sum newly
        reaches (:func:`~ccnl_engine.extra_month.cumulated.rules.cumulated_rateos`);
        under the twenty-sixths rule it credits the working days served over
        26, at most one month; under the calendar one the days served over
        those of the month, under the weekday one those from Monday to Friday
        over the month's; under the rule of the higher of the two, the
        higher of the two credits, its days summed.
    """
    if service.whole:
        return Decimal(1), service.known, before
    if rule is None:
        return Decimal(0), False, before
    if rule in {MonthCredit.CALENDAR_DAYS, MonthCredit.WEEKDAYS_SHARE}:
        days = Decimal(service.served) / service.days
        week = Decimal(service.weekdays) / service.month_weekdays
        part = days if rule is MonthCredit.CALENDAR_DAYS else week
        return part, service.known, before
    share = Decimal(min(service.working, TWENTY_SIX)) / TWENTY_SIX
    if rule is MonthCredit.TWENTY_SIXTHS:
        return share, service.known, before
    if rule in _CUMULATING:
        after = before + service.served
        new = Decimal(int(cumulated_rateos(after) - cumulated_rateos(before)))
        if rule is MonthCredit.TWENTY_SIXTHS_OR_CUMULATED:
            new = max(new, share)
        return new, service.known, after
    credited = rule.credits(service.served, service.days)
    return Decimal(int(credited)), service.known, before
