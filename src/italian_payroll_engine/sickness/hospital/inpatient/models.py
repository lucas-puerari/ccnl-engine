"""The pay bands an agreement states for the days in hospital."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand


class InpatientTreatment(BaseModel):
    """The ordinary net pay bands substituted only on inpatient dates."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[SicknessDayBand, ...]
    follows_indemnity: bool = False
    provenance: RuleProvenance
