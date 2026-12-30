"""Count episode days subject to treatment exclusions."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["count_day", "unsummed"]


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


def unsummed(treatment: YearTreatment) -> bool:
    """Return whether an illness of the last twelve months is not added up.

    A comporto in calendar months is of each illness: the CCNL does not
    state how several add up.

    Returns:
        ``True`` with such a comporto and a sick day of another illness in
        the twelve months that end on the first day of the episode.
    """
    band = treatment.band
    if band is None or band.comporto_months is None:
        return False
    first = window_start(treatment.episode.started_on, 1)
    chain = treatment.chain
    return any(e.ended_on >= first and e not in chain for e in treatment.earlier)
