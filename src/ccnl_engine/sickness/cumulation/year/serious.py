"""Additional-day rates for a documented serious illness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.year.rules import YearTreatment


def serious_rate(treatment: YearTreatment, day: date, count: int) -> Decimal | None:
    """Rate of the additional days (Studi art. 121), carenza days included.

    Returns:
        The rate of the serious-illness band holding on the day, if any.
    """
    if not treatment.episode.serious_illness:
        return None
    window = treatment.window
    paid_count = treatment.window_days(window, day) if window is not None else count
    bands = treatment.rules.serious_day_bands
    band = next((b for b in bands if b.holds(paid_count)), None)
    return None if band is None else band.integration_rate
