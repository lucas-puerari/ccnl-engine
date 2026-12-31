"""Count episode days subject to treatment exclusions."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.comporto.rules import hospital_days
from italian_payroll_engine.sickness.window.rules import window_start

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["count_day", "unsummed"]


def count_day(
    treatment: YearTreatment, index: int, day: date, chain: tuple[SicknessEpisode, ...]
) -> int:
    """Count the day against one illness, excluding qualifying absences once.

    Returns:
        Days counted toward the episode or calendar-year limit.
    """
    rules = treatment.rules
    if rules.comporto_calendar_year:
        return treatment.year_days(day)
    hospital = rules.comporto_chain_hospital_excluded
    if hospital:
        index -= sum(hospital_days(e, e.started_on, day) for e in chain)
    if rules.excluded_treatment_days:
        index -= sum(
            excluded <= day
            and (not hospital or not hospital_days(e, excluded, excluded))
            for e in chain
            for excluded in e.excluded_comporto_days or ()
        )
    return index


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
