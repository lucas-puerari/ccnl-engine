"""The clause that sizes the probation of a fixed-term contract."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FixedTermProbation"]


class FixedTermProbation(BaseModel):
    """Probation of a fixed-term contract as a part of its planned length.

    Autoscuole art. 41 c. 15: "pari a 1/3 della durata prevista per il
    rapporto di lavoro a tempo determinato".

    Attributes:
        divisor: The part, as the number the length is divided by (3).
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    divisor: int = Field(ge=1)
    provenance: RuleProvenance
