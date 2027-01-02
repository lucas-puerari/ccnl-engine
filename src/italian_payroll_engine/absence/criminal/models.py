"""Agreement-specific fractions of ordinary pay during a criminal-case suspension."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class CriminalSuspensionRule(BaseModel):
    """Share of table pay and whether individual seniority remains payable whole.

    ``use_working_day_quota`` prices a partial month using declared working
    days and the agreement divisor rather than the standard calendar / 30.
    ``table_includes_seniority`` puts scale steps in the percentage base
    instead of paying them separately. RIA is independent of scale steps.
    An empty ``level_codes`` applies to every level.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    table_share: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    seniority_whole: bool
    use_working_day_quota: bool = False
    table_includes_seniority: bool = False
    level_codes: tuple[str, ...] = ()
    provenance: RuleProvenance
