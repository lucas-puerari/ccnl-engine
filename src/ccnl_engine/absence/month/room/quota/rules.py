"""What the absences of a month deduct at most when its terms change inside it.

Each payable day has the quota of its stretch.  The bound is the one of
:func:`~ccnl_engine.absence.month.rules.deduction_limit` with the days counted
one by one: with a single quota the two are the same.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.month.room.models import StretchQuota
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["changed_limit", "day_quota"]

_ZERO = Decimal(0)


def day_quota(pay: MonthPay, terms: HourlyTerms) -> Decimal:
    """Return the pay of a day worked.

    Returns:
        The daily quota, the hours of a day for a CCNL that deducts by the hour;
        0 there for a part-time worker, whose day has other hours.
    """
    if pay.quota.daily_hours is not None and terms.part_time:
        return _ZERO
    return pay.monthly / pay.quota.divisor * (pay.quota.daily_hours or 1)


def _highest(
    days: Iterable[date], stretches: tuple[StretchQuota, ...], most: Decimal | int
) -> Decimal:
    """Return the sum of the ``most`` highest quotas of ``days``.

    Returns:
        The sum, a part of a day at the next quota; of all the quotas when the
        days are fewer.
    """
    quotas = [
        next(s.quota for s in reversed(stretches) if s.starts_on <= day) for day in days
    ]
    quotas.sort(reverse=True)
    whole = int(most)
    part = sum(quotas[whole : whole + 1], _ZERO) * (most - whole)
    return sum(quotas[:whole], _ZERO) + part


def changed_limit(
    pay: Decimal,
    stretches: tuple[StretchQuota, ...],
    absent: tuple[date, ...],
    left: tuple[date, ...],
    paid: Decimal | int,
    out: int = 0,
) -> Decimal:
    """Return the most the absences of a month whose terms change deduct.

    Args:
        pay: Pay of the month the absences reduce.
        stretches: The quota of a day on each stretch, in day order.
        absent: Payable days an absence holds, those of its hours too for a CCNL
            that deducts by the hour.
        left: Payable days no absence holds whole.
        paid: How many quotas the absences leave at least
            (:func:`~ccnl_engine.absence.month.rules.paid_quotas`).
        out: Payable days out of the employment ``pay`` has lost already.

    Returns:
        ``pay`` less the quotas of the days left, the highest when a clause
        leaves one alone; never less than the absent days up to half of the
        month, the highest first, nor more than ``pay``.
    """
    half = max((len({*absent, *left}) + out) // 2 - out, 0)
    kept = _highest(left, stretches, paid)
    return min(pay, max(pay - kept, _highest(absent, stretches, half)))
