"""Whether a notice band is for a worker: level, cause, category, service, hours."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.period.inputs import (
        DismissalGround,
        TerminationCause,
    )
    from italian_payroll_engine.termination.notice.band.models import NoticeBand

__all__ = ["applies", "covers", "fits", "in_force"]


def applies(
    band: NoticeBand,
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    hired_on: date | None = None,
    ground: DismissalGround | None = None,
) -> bool:
    """Return whether the band covers ``level``, ``cause`` and ``category``.

    Returns:
        ``True`` for its levels and causes, for its categories or any
        category when it names none, for a hire within its cohort
        (any hire, a known one or not, when it states none), and for
        its dismissal grounds (any, when it names none).
    """
    first, last = band.cohort
    within = (first is None and last is None) or (
        hired_on is not None
        and (first is None or first <= hired_on)
        and (last is None or hired_on <= last)
    )
    return (
        level in band.levels
        and cause in band.causes
        and (not band.categories or category in band.categories)
        and within
        and (not band.grounds or ground in band.grounds)
    )


def covers(band: NoticeBand, months: int, *, part_month: bool = False) -> bool:
    """Return whether the band covers a service of ``months`` months.

    Args:
        band: The band.
        months: Completed months of service.
        part_month: Whether the service runs some days past them.

    Returns:
        ``True`` without a ceiling, below it, and at it unless the
        service runs past it and the band counts the service to the day.
    """
    ceiling = band.up_to_months
    if ceiling is None or months < ceiling:
        return True
    return months == ceiling and (band.completed_months or not part_month)


def fits(band: NoticeBand, weekly_hours: Decimal | None) -> bool:
    """Return whether the band is for a worker of ``weekly_hours``.

    Returns:
        ``True`` for a band of any hours; else for hours stated within it.
    """
    low, below = band.hours
    if low is None and below is None:
        return True
    return (
        weekly_hours is not None
        and (low is None or weekly_hours >= low)
        and (below is None or weekly_hours < below)
    )


def in_force(band: NoticeBand, received_on: date | None) -> bool:
    """Return whether the band is for an act received on ``received_on``.

    Returns:
        ``True`` for a band of any day; else for a known day within it.
    """
    first, last = band.acts
    if first is None and last is None:
        return True
    return (
        received_on is not None
        and (first is None or first <= received_on)
        and (last is None or received_on <= last)
    )
