"""A contractual worker share of the voucher cost above a standard meal."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class MealContribution(BaseModel):
    """The fraction of the excess voucher cost borne by the worker."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    numerator: int = Field(ge=1)
    denominator: int = Field(ge=1)
    provenance: RuleProvenance
