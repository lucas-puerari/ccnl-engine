"""End of an entry level counted in months of effective service.

Portieri, Tabella C note (PDF p. 11): the C4 1° impiego rate is due "per un
periodo massimo di 12 mesi di effettivo servizio".  The months run from the
hire date; every day that is not effective service (sickness, unpaid
absence, maternity or parental leave, injury) pushes the end one day later,
those inside the extension too, so the end is a fixed point.

The run of the month that holds the end pays the target level for the
whole month: the entry rate is never paid beyond the months of service.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["months_later", "past_service", "service_end"]


def months_later(start: date, months: int) -> date:
    """Return the day ``months`` calendar months after ``start``.

    Returns:
        The same day of the month, or the last day of a shorter month
        (31 January plus one month is 28 or 29 February).
    """
    index = start.month - 1 + months
    year, month = start.year + index // 12, index % 12 + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))


def service_end(hired_on: date, months: int, absent: Iterable[date]) -> date:
    """Return the first day after ``months`` months of effective service.

    Args:
        hired_on: First day of the employment.
        months: Months of effective service of the entry level.
        absent: Days not of effective service; days before the hire are
            ignored.

    Returns:
        The calendar end, one day later per absent day before it.
    """
    days = sorted({day for day in absent if day >= hired_on})
    base = months_later(hired_on, months)
    end = base
    while True:
        moved = base + timedelta(days=sum(1 for day in days if day < end))
        if moved == end:
            return end
        end = moved


def past_service(
    hired_on: date, months: int, absent: Iterable[date], competence: date
) -> bool:
    """Return whether the month of ``competence`` holds the end of service.

    Returns:
        ``True`` when the end of :func:`service_end` falls on or before the
        last day of the month, so the run pays the target level.
    """
    last = calendar.monthrange(competence.year, competence.month)[1]
    return service_end(hired_on, months, absent) <= competence.replace(day=last)
