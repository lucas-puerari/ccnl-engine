"""A daily work allowance retained on qualifying sick days."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class HospitalDailyAllowance(BaseModel):
    """Daily allowance retained at a special rate outside the sick-pay target."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    amount: Decimal = Field(gt=0)
    role: str
    stay_day: int = Field(ge=1)
    ordinary_day: int = Field(ge=1)
    continuation_share: Decimal = Field(gt=0, le=1)
    provenance: RuleProvenance
