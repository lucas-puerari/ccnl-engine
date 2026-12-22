"""Count episode days subject to treatment exclusions."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.year.rules import YearTreatment
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["count_day", "limit_on"]


def count_day(
    treatment: YearTreatment, index: int, day: date, chain: tuple[SicknessEpisode, ...]
) -> int:
    """Count the day against one illness, excluding qualifying treatment.

    Returns:
        Days counted toward the episode or calendar-year limit.
    """
    count = (
        treatment.year_days(day) if treatment.rules.comporto_calendar_year else index
    )
    if (
        not treatment.rules.excluded_treatment_days
        or treatment.rules.comporto_calendar_year
    ):
        return count
    return count - sum(
        excluded <= day for e in chain for excluded in e.excluded_comporto_days or ()
    )


def limit_on(treatment: YearTreatment, day: date) -> int:
    """Return the comporto the count of ``day`` is compared with.

    Returns:
        The days of the calendar months of the band for an illness with no
        earlier sick day in the year, otherwise the limit in days.
    """
    band = treatment.band
    if band is None or band.comporto_months is None:
        return treatment.limit
    year_start = date(day.year, 1, 1)
    first = max(treatment.episode.started_on, year_start)
    if treatment.days_from(year_start, first) > 1:
        return treatment.limit
    return (months_after(first, band.comporto_months) - first).days
