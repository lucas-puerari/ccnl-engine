"""A per-academic-year limit on one fixed-term appointment's allowance."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class AppointmentLimit(BaseModel):
    """Maximum paid months in each year beginning at ``year_start_month``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str
    months: int = Field(ge=1, le=12)
    year_start_month: int = Field(ge=1, le=12)
    provenance: RuleProvenance
