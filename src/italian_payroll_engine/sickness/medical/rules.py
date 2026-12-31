"""Convert hours from the dated visit history into completed sickness days."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.models import SicknessEpisode


def split_visit_days(
    episodes: list[SicknessEpisode],
    first: date,
    last: date,
    hours_per_day: Decimal | None,
) -> tuple[list[SicknessEpisode], int]:
    """Keep whole sickness episodes separate from converted appointment hours.

    Returns:
        The whole-day episodes and the completed days of visits in the window.
    """
    if hours_per_day is None:
        return episodes, 0
    whole: list[SicknessEpisode] = []
    hours = Decimal(0)
    for episode in episodes:
        if episode.medical_visit_hours is None:
            whole.append(episode)
        elif first <= episode.started_on <= last:
            hours += episode.medical_visit_hours
    return whole, int(hours // hours_per_day)
