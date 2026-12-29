"""What a CCNL says on the TFR paid in advance."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["TfrAdvanceRule"]


class TfrAdvanceRule(BaseModel):
    """The advance a worker may ask for under the CCNL.

    Lavoro domestico art. 41 c. 2: "I datori di lavoro anticiperanno, a
    richiesta del lavoratore e per non più di una volta all'anno, il T.F.R.
    nella misura massima del 70% di quanto maturato."  The rule bounds what
    the worker may demand, not what the employer may pay.

    Attributes:
        max_share: Largest share of the accrued TFR the worker may ask for.
        once_a_year: Whether the worker may ask once a year.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    once_a_year: bool
    provenance: RuleProvenance
