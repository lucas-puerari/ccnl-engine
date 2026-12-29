"""The four abolished festivities on whose days a permit accrues.

Terme Federterme art. 32: "per le residue 4 ex festività infrasettimanali
abolite dalla Legge 5 marzo 1977, n. 54 [...] a fronte della sussistenza del
rapporto di lavoro con diritto alla retribuzione nelle suddette giornate, la
lavoratrice/il lavoratore avrà il diritto ad usufruire di corrispondenti
giornate di riposo compensativo".  Each day accrues a quarter of the yearly
hours to a worker employed on it and not on an absence that suspends the
accrual, instead of a twelfth a month.

L. 54/1977 art. 1 abolished San Giuseppe, the Ascension, Corpus Domini and
Santi Pietro e Paolo; the Epiphany it also names is a holiday again.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.models import easter_sunday

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["abolished_festivities", "festivities_served", "festivity_twelfths"]

#: Days from Easter to the Thursdays of the Ascension and of Corpus Domini.
_ASCENSION = timedelta(days=39)
_CORPUS_DOMINI = timedelta(days=60)


def abolished_festivities(year: int) -> tuple[date, ...]:
    """Return the days of the four abolished festivities in ``year``.

    Returns:
        San Giuseppe, the Ascension, Corpus Domini and Santi Pietro e Paolo.
    """
    easter = easter_sunday(year)
    return (
        date(year, 3, 19),
        easter + _ASCENSION,
        easter + _CORPUS_DOMINI,
        date(year, 6, 29),
    )


def festivity_twelfths(served: int) -> Decimal:
    """Return the twelfths of the yearly hours ``served`` festivities accrue.

    Returns:
        Three each, a quarter of the year for one of the four.
    """
    return Decimal(3 * served)


def festivities_served(
    month: date,
    period: EmploymentPeriod | None,
    suspended: frozenset[date],
    weekday_hours: tuple[Decimal, ...] | None = None,
) -> int:
    """Return the abolished festivities of a month the worker was employed on.

    Args:
        month: Any day of the competence month.
        period: The employment, ``None`` when not stated: every day counts.
        suspended: Days of absences that suspend the accrual.
        weekday_hours: Ordinary hours Monday to Sunday; ``None`` retains the
            historical rule without a schedule check.

    Returns:
        The number of days, zero in a month without one.
    """
    return sum(
        day.month == month.month
        and day not in suspended
        and (weekday_hours is None or weekday_hours[day.weekday()] > 0)
        and (
            period is None
            or (
                period.started_on <= day
                and (period.ended_on is None or day <= period.ended_on)
            )
        )
        for day in abolished_festivities(month.year)
    )
