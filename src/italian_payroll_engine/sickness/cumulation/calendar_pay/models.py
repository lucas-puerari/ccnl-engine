"""The calendar-year days an agreement pays in full."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class CalendarFullPay(BaseModel):
    """Full pay for at most ``days`` calendar-year recognised sickness days."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    days: int = Field(ge=1)
    provenance: RuleProvenance
