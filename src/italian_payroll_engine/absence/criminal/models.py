"""Agreement-specific fractions of ordinary pay during a criminal-case suspension."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class CriminalSuspensionRule(BaseModel):
    """Share of table pay and whether individual seniority remains payable whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    table_share: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    seniority_whole: bool
    provenance: RuleProvenance
