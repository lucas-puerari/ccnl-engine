"""An individual guarantee maintained relative to a comparator grade."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class RelativeAbsorption(BaseModel):
    """Keep a named individual guarantee relative to another grade's pay."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    level: str
    comparison_level: str
    bare_step_difference: Decimal = Field(ge=0)
    provenance: RuleProvenance
