"""End of an entry level counted in months of effective service.

Portieri, Tabella C note (PDF p. 11): the C4 1° impiego rate is due "per un
periodo massimo di 12 mesi di effettivo servizio".  The months run from the
hire date; every day that is not effective service pushes the end one day
later, those inside the extension too, so the end is a fixed point.  The
hours of an absence of hours add up to days at the worker's daily hours.

The run of the month that holds the end pays the target level for the
whole month: the entry rate is never paid beyond the months of service.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

__all__ = ["Absences", "months_later", "past_service", "service_end"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class Absences:
    """Time not of effective service the run knows.

    Attributes:
        days: Calendar days absent for the whole day.
        hours: Hours absent on other days, as ``(day, hours)`` pairs.
        daily_hours: Hours of a working day of the worker, above zero, that
            turn the hours into days.
    """

    days: frozenset[date] = frozenset()
    hours: tuple[tuple[date, Decimal], ...] = ()
    daily_hours: Decimal = Decimal(8)

    def before(self, start: date, end: date) -> int:
        """Return the whole days not of service from ``start`` to before ``end``.

        Returns:
            The absent days in the range, and the hours of the other days
            in the range over the daily hours, rounded down.
        """
        whole = sum(1 for day in self.days if start <= day < end)
        part = sum(
            (h for day, h in self.hours if start <= day < end and day not in self.days),
            _ZERO,
        )
        return whole + int(part // self.daily_hours)


def months_later(start: date, months: int) -> date:
    """Return the day ``months`` calendar months after ``start``.

    Returns:
        The same day of the month, or the last day of a shorter month
        (31 January plus one month is 28 or 29 February).
    """
    index = start.month - 1 + months
    year, month = start.year + index // 12, index % 12 + 1
    return date(year, month, min(start.day, calendar.monthrange(year, month)[1]))


def service_end(hired_on: date, months: int, absent: Absences) -> date:
    """Return the first day after ``months`` months of effective service.

    Args:
        hired_on: First day of the employment.
        months: Months of effective service of the entry level.
        absent: Time not of effective service; before the hire it is ignored.

    Returns:
        The calendar end, one day later per absent day before it.
    """
    base = months_later(hired_on, months)
    end = base
    while True:
        moved = base + timedelta(days=absent.before(hired_on, end))
        if moved == end:
            return end
        end = moved


def past_service(
    hired_on: date, months: int, absent: Absences, competence: date
) -> bool:
    """Return whether the month of ``competence`` holds the end of service.

    Returns:
        ``True`` when the end of :func:`service_end` falls on or before the
        last day of the month, so the run pays the target level.
    """
    last = calendar.monthrange(competence.year, competence.month)[1]
    return service_end(hired_on, months, absent) <= competence.replace(day=last)
