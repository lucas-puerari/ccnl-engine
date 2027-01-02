"""Agreement-specific fractions of ordinary pay during a criminal-case suspension."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class SuspensionElements(BaseModel):
    """Elements and allowances the percentage counts as table pay.

    ``codes`` are individual elements the caller states, for a salary made of
    the tabellare and of its differentials, or fixed allowances of the level
    the clause adds to the salary (police pensionable allowance). An empty
    ``level_codes`` applies to every level.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    codes: tuple[str, ...] = Field(min_length=1)
    level_codes: tuple[str, ...] = ()
    provenance: RuleProvenance


class CriminalSuspensionRule(BaseModel):
    """Share of table pay and whether individual seniority remains payable whole.

    ``use_working_day_quota`` prices a partial month using declared working
    days and the agreement divisor rather than the standard calendar / 30.
    ``table_includes_seniority`` puts scale steps in the percentage base
    instead of paying them separately. RIA is independent of scale steps.
    ``table_elements`` are paid at the same share as the table pay.
    An empty ``level_codes`` applies to every level.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    table_share: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    seniority_whole: bool
    use_working_day_quota: bool = False
    table_includes_seniority: bool = False
    table_elements: SuspensionElements | None = None
    level_codes: tuple[str, ...] = ()
    provenance: RuleProvenance
