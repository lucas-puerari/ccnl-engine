"""The first and last day of a calendar month."""

from __future__ import annotations

import calendar
from datetime import date

__all__ = ["month_bounds"]


def month_bounds(year: int, month: int) -> tuple[date, date]:
    """Return the first and last day of a calendar month.

    Returns:
        ``(first, last)`` dates of ``month`` in ``year``.
    """
    first = date(year, month, 1)
    return first, date(year, month, calendar.monthrange(year, month)[1])
