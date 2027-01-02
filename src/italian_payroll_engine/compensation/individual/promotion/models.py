"""Contract policy for absorption on promotion."""

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class PromotionAbsorption(BaseModel):
    """The codes an increase to a higher grade absorbs, collectively."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    codes: frozenset[str] = Field(min_length=1)
    provenance: RuleProvenance
