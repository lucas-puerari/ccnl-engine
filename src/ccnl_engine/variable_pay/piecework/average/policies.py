"""The average piecework profit of a span of days."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

__all__ = ["profit_between"]


def profit_between(
    profit: Mapping[date, Decimal],
    first: date,
    last: date,
    off: frozenset[date] = frozenset(),
) -> Decimal:
    """Return the average profit of the days from ``first`` to ``last``.

    Returns:
        The sum of ``profit`` over the days it holds but those ``off``, not rounded.
    """
    days = (d for d in profit if first <= d <= last and d not in off)
    return sum((profit[d] for d in days), Decimal(0))
