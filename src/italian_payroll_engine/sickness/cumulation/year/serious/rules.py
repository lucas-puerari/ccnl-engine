"""Additional-day rates and job protection of a documented serious illness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode


def certified_limit(episode: SicknessEpisode, rules: SicknessRules) -> int | None:
    """Return the comporto the CCNL sets for the certified illness.

    Returns:
        The days for a listed grave pathology or a life-saving therapy,
        ``None`` for another illness or without such a clause.
    """
    if not episode.serious_illness:
        return None
    if episode.serious_illness_kind is (
        SeriousIllnessKind.CERTIFIED_LISTED_GRAVE_PATHOLOGY
    ):
        return rules.other_serious_comporto_days
    if episode.serious_illness_kind is (
        SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
    ):
        return rules.therapy_comporto_days
    return None


def serious_rate(treatment: YearTreatment, day: date, count: int) -> Decimal | None:
    """Rate of the additional days (Studi art. 121), carenza days included.

    Returns:
        The rate of the serious-illness band holding on the day, if any.
    """
    if not treatment.episode.serious_illness or (
        treatment.rules.serious_therapy_only
        and treatment.episode.serious_illness_kind
        is not SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
    ):
        return None
    window = treatment.window
    paid_count = treatment.window_days(window, day) if window is not None else count
    bands = treatment.rules.in_force(day).serious_day_bands
    band = next((b for b in bands if b.holds(paid_count)), None)
    return None if band is None else band.integration_rate
