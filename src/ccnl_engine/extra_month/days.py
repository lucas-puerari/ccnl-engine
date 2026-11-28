"""The calendar days of an absence and the working days of a span."""

from __future__ import annotations

from datetime import date, timedelta

__all__ = ["absence_days", "week_days"]


def absence_days(first: date, last: date) -> frozenset[date]:
    """Return every calendar day from ``first`` to ``last`` inclusive.

    Returns:
        The days of the range, empty when ``last`` precedes ``first``.
    """
    span = (last - first).days + 1
    return frozenset(first + timedelta(days=i) for i in range(max(0, span)))


def week_days(
    first: date, last: date, excluded: frozenset[date], per_week: int = 6
) -> int:
    """Return the days from ``first`` to ``last`` among the first of each week.

    Args:
        first: First day of the span.
        last: Last day of the span.
        excluded: Days not counted.
        per_week: Days counted in each week from Monday: 6 to Saturday,
            5 to Friday.

    Returns:
        The days not in ``excluded`` whose weekday is below ``per_week``;
        zero when ``last`` precedes ``first``.
    """
    days = absence_days(first, last) - excluded
    return sum(1 for d in days if d.weekday() < per_week)
