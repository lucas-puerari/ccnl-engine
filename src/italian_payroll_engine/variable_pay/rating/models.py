"""A contractual premium floor on individually selected performance awards."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class RatingPremiumFloor(BaseModel):
    """Minimum uplift as a share of the mean award for positive ratings."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    share: Decimal = Field(gt=0)
    provenance: RuleProvenance
