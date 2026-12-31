"""Distinct wage bands on inpatient dates, without closing outpatient banks."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.day.models import SickPayRules


class InpatientTreatment(BaseModel):
    """The ordinary net pay bands substituted only on inpatient dates."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[SicknessDayBand, ...]
    follows_indemnity: bool = False
    provenance: RuleProvenance


def inpatient_day(
    rules: SickPayRules, treatment: CcnlDay, index: int, day: date, *, admitted: bool
) -> tuple[SickPayRules, CcnlDay, bool]:
    """Overlay inpatient bands on the applicable protection and daily treatment.

    Returns:
        The rules, target and whether net treatment is used on the day.
    """
    hospital = rules.ccnl.inpatient_treatment
    if not admitted or hospital is None:
        return rules, treatment, False
    rates = rules.ccnl.model_copy(
        update={"integration_follows_indemnity": hospital.follows_indemnity}
    )
    band = next((band for band in hospital.bands if band.holds(index)), None)
    if band is not None and day not in rules.holidays:
        treatment = replace(treatment, rate=band.integration_rate)
    return replace(rules, ccnl=rates), treatment, True
