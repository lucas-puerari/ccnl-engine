"""Count episode days subject to treatment exclusions."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.year.rules import YearTreatment
    from ccnl_engine.sickness.models import SicknessEpisode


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
