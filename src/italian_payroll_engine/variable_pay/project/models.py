"""An annual per-worker cap on designated project payments."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class ProjectPayCap(BaseModel):
    """Share of annual salary allowed for designated events.

    If ``salary_fact`` is set, the employer certifies the eligible annual
    salary instead of using the agreement table.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=0, le=1)
    salary_fact: bool = False
    provenance: RuleProvenance
