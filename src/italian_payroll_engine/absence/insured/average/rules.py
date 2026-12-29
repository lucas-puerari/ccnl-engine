"""The injury top-up to a share of the average daily pay of INAIL.

Studi professionali art. 123: the employer tops the indemnity up "fino a
raggiungere il 75% [...] della retribuzione media giornaliera, calcolata con
le modalità stabilite dallo stesso INAIL".  The target is on the insurer's own
daily earnings and on the calendar days it pays, not on the CCNL quotas of the
working days.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

__all__ = ["average_top_up"]

_ZERO = Decimal(0)


def average_top_up(
    rate: Decimal, daily: Decimal, shares: dict[date, Decimal]
) -> tuple[Decimal, frozenset[date]]:
    """Return what the days lack to ``rate`` of the INAIL daily earnings.

    Args:
        rate: The share of the average daily pay the CCNL reaches.
        daily: The average daily pay of INAIL.
        shares: What INAIL pays for each day; empty when it pays nothing.

    Returns:
        The employer's top-up, rounded to the cent, and the days it tops up:
        those INAIL pays below ``rate``.
    """
    gaps = {day: rate * daily - share for day, share in shares.items()}
    short = {day: gap for day, gap in gaps.items() if gap > _ZERO}
    return money(sum(short.values(), _ZERO)), frozenset(short)
