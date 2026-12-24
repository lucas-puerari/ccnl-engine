"""What the absences of a month deduct at most when its terms change inside it.

Each payable day has the quota of its stretch.  The bound is the one of
:func:`~ccnl_engine.absence.month.rules.deduction_limit` with the days counted
one by one: with a single quota the two are the same.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.month.room.models import StretchQuota

__all__ = ["changed_limit", "day_quota"]

_ZERO = Decimal(0)


def day_quota(pay: MonthPay) -> Decimal:
    """Return the pay of a day worked.

    Returns:
        The daily quota, 0 for a CCNL that deducts by the hour: the pay alone
        limits its absences.
    """
    if pay.quota.method is DailyDivisorMethod.BY_HOURLY:
        return _ZERO
    return pay.monthly / pay.quota.divisor


def _highest(
    days: Iterable[date], stretches: tuple[StretchQuota, ...], most: int
) -> Decimal:
    """Return the sum of the ``most`` highest quotas of ``days``.

    Returns:
        The sum; of all the quotas when the days are fewer.
    """
    quotas = [
        next(s.quota for s in reversed(stretches) if s.starts_on <= day) for day in days
    ]
    return sum(sorted(quotas, reverse=True)[:most], _ZERO)


def changed_limit(
    pay: Decimal,
    stretches: tuple[StretchQuota, ...],
    absent: tuple[date, ...],
    left: tuple[date, ...],
    paid: int,
) -> Decimal:
    """Return the most the absences of a month whose terms change deduct.

    Args:
        pay: Pay of the month the absences reduce.
        stretches: The quota of a day on each stretch, in day order.
        absent: Payable days an absence holds whole.
        left: Payable days no absence covers.
        paid: How many quotas the absences leave at least
            (:func:`~ccnl_engine.absence.month.rules.paid_quotas`).

    Returns:
        ``pay`` less the quotas of the days left, the highest when a clause
        leaves one alone; never less than the absent days up to half of the
        month, the highest first, nor more than ``pay``.
    """
    half = (len(absent) + len(left)) // 2
    kept = _highest(left, stretches, paid)
    return min(pay, max(pay - kept, _highest(absent, stretches, half)))
