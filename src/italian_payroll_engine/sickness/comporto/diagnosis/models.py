"""Independent job protection for a documented diagnosis."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind


class DiagnosisProtection(BaseModel):
    """Protect employment without extending the ordinary employer pay bank."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    diagnosis: SeriousIllnessKind
    protected_months: int = Field(ge=1)
    lookback_months: int = Field(ge=1)
    permanent_only: bool = False
    provenance: RuleProvenance
