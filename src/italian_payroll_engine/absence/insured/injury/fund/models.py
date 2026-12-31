"""The limits of a fund that pays an injured worker outside payroll."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["DirectFundOffset"]


class DirectFundOffset(BaseModel):
    """Dated daily and annual limits on a fund payment made outside payroll."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective_from: date
    daily_cap: Decimal = Field(gt=0)
    target_share: Decimal = Field(gt=0, le=1)
    annual_days: int = Field(gt=0)
    surgery_annual_days: int = Field(gt=0)
    provenance: RuleProvenance
