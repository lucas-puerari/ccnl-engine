"""Additional-day rates and job protection of a documented serious illness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.window.rules import day_after_months, window_start

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode


def protect_diagnosis(
    treatment: YearTreatment, day: date, ordinary: CcnlDay
) -> CcnlDay:
    """Apply diagnosis-specific job protection.

    Returns:
        The day with added protection but no employer pay, or the ordinary day.
    """
    rule, worker = treatment.rules.diagnosis_protection, treatment.worker
    temporary = worker.fixed_term or worker.apprentice
    if (
        not ordinary.beyond_comporto
        or rule is None
        or treatment.episode.serious_illness_kind != rule.diagnosis
        or (rule.permanent_only and temporary)
    ):
        return ordinary
    start = treatment.chain[-1].started_on
    limit = (day_after_months(start, rule.protected_months) - start).days
    if treatment.days_from(window_start(day, 0, rule.lookback_months), day) > limit:
        return ordinary
    return replace(
        ordinary, beyond_comporto=False, carenza_rate=Decimal(0), employer_unpaid=True
    )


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
