"""The share of a twelfth a month of service credits under a month rule."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.extra_month.models import cumulated_rateos
from ccnl_engine.leave.types import MonthCredit

if TYPE_CHECKING:
    from ccnl_engine.leave.accrual.rules import MonthService

__all__ = ["TWENTY_SIX", "month_credit"]

#: Working days of a month counted in twenty-sixths.
TWENTY_SIX = 26


def month_credit(
    rule: MonthCredit | None, service: MonthService, before: int
) -> tuple[Decimal, bool, int]:
    """Return the months the month credits, whether exact, and the days summed.

    Returns:
        ``(months, exact, fraction_days)``: a whole month always credits
        one; a month fraction follows ``rule``, nothing, inexactly, without
        one; under a cumulating rule its days add to the ``before`` days of
        the fractions of the year and credit the rateos the sum newly
        reaches (:func:`~ccnl_engine.extra_month.models.cumulated_rateos`);
        under the twenty-sixths rule it credits the working days served over
        26, at most one month.
    """
    if service.whole:
        return Decimal(1), service.known, before
    if rule is None:
        return Decimal(0), False, before
    if rule is MonthCredit.CUMULATED:
        after = before + service.served
        new = cumulated_rateos(after) - cumulated_rateos(before)
        return Decimal(int(new)), service.known, after
    if rule is MonthCredit.TWENTY_SIXTHS:
        share = Decimal(min(service.working, TWENTY_SIX)) / TWENTY_SIX
        return share, service.known, before
    credited = rule.credits(service.served, service.days)
    return Decimal(int(credited)), service.known, before
