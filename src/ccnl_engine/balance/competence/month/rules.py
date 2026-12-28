"""The closed months several clauses read, joined into one history."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.balance.competence.month.models import ClosedMonth

if TYPE_CHECKING:
    from datetime import date

__all__ = ["joined_months"]


def joined_months(*histories: tuple[ClosedMonth, ...]) -> tuple[ClosedMonth, ...]:
    """Join the months each clause keeps.

    Returns:
        One entry a month, oldest first, with each fact from the first history
        that knows it.
    """
    joined: dict[date, ClosedMonth] = {}
    for month in (m for history in histories for m in history):
        known = joined.get(month.month, month)
        joined[month.month] = ClosedMonth(
            month.month,
            month.ordinary_hours
            if known.ordinary_hours is None
            else known.ordinary_hours,
            month.commissions if known.commissions is None else known.commissions,
            month.extra_hours if known.extra_hours is None else known.extra_hours,
        )
    return tuple(joined[first] for first in sorted(joined))
