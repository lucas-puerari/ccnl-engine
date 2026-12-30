"""Distinct absence days in a shared economic treatment window."""

from __future__ import annotations

from datetime import date


def absence_days(spans: tuple[tuple[date, date], ...], first: date, last: date) -> int:
    """Count each calendar day in the intersecting absence spans once.

    Returns:
        The number of distinct dates within the inclusive window.
    """
    return len({
        day
        for start, end in spans
        for day in range(max(first, start).toordinal(), min(last, end).toordinal() + 1)
    })
