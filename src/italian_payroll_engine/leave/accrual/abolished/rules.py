"""Abolished festivities on whose days a permit accrues.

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
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.holiday.models import easter_sunday

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = [
    "AbolishedDay",
    "abolished_festivities",
    "festivities_served",
    "festivity_twelfths",
]


class AbolishedDay(StrEnum):
    """A fixed or movable date recognized as an abolished holiday."""

    SAINT_JOSEPH = "03-19"
    ASCENSION = "ascension"
    CORPUS_DOMINI = "corpus_domini"
    SAINTS_PETER_AND_PAUL = "06-29"
    NATIONAL_UNITY = "11-04"


_MOVABLE = {AbolishedDay.ASCENSION: 39, AbolishedDay.CORPUS_DOMINI: 60}
DEFAULT_ABOLISHED_DAYS = (
    AbolishedDay.SAINT_JOSEPH,
    AbolishedDay.ASCENSION,
    AbolishedDay.CORPUS_DOMINI,
    AbolishedDay.SAINTS_PETER_AND_PAUL,
)


def abolished_festivities(
    year: int, days: tuple[AbolishedDay, ...] = DEFAULT_ABOLISHED_DAYS
) -> tuple[date, ...]:
    """Resolve an agreement's abolished festivities in ``year``.

    Returns:
        The calendar dates of the selected fixed and movable holidays.
    """
    easter = easter_sunday(year)
    return tuple(
        easter + timedelta(days=_MOVABLE[day])
        if day in _MOVABLE
        else date.fromisoformat(f"{year:04d}-{day.value}")
        for day in days
    )


def festivity_twelfths(served: int, days: int = len(DEFAULT_ABOLISHED_DAYS)) -> Decimal:
    """Return the twelfths of yearly hours for the served festivities.

    Returns:
        Twelve divided by the number of dates in the agreement per day served.
    """
    return Decimal(12 * served) / days


def festivities_served(
    month: date,
    period: EmploymentPeriod | None,
    suspended: frozenset[date],
    weekday_hours: tuple[Decimal, ...] | None = None,
    *,
    days: tuple[AbolishedDay, ...] = DEFAULT_ABOLISHED_DAYS,
    patron: str | None = None,
) -> int:
    """Return the abolished festivities of a month the worker was employed on.

    Args:
        month: Any day of the competence month.
        period: The employment, ``None`` when not stated: every day counts.
        suspended: Days of absences that suspend the accrual.
        weekday_hours: Ordinary hours Monday to Sunday; ``None`` retains the
            historical rule without a schedule check.
        days: Abolished holidays recognized by the agreement.
        patron: Local public holiday as MM-DD, excluded if it coincides.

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
        for day in abolished_festivities(month.year, days)
        if day.isoformat()[5:] != patron
    )
