"""An annual per-worker cap on designated project payments."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ProjectPayCap(BaseModel):
    """Share of the annual tabular salary allowed for designated events."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=0, le=1)
    provenance: RuleProvenance
