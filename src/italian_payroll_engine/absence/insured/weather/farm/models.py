"""The CISOA, the wage guarantee of the farm workers, and what the CCNL adds."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FarmGuarantee", "FarmStopRules"]


class FarmGuarantee(BaseModel):
    """The days the CISOA covers (L. 457/1972 art. 8).

    Attributes:
        days_a_year: Days a year at most (90).
        direct_from: First day of the weather stops INPS pays itself, to the
            fixed-term workers too and for half a day (D.L. 107/2026 art. 6 c. 2).
        direct_until: The day after the last one.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    days_a_year: int = Field(gt=0)
    direct_from: date
    direct_until: date
    provenance: RuleProvenance


class FarmStopRules(BaseModel):
    """What a farm CCNL adds to the CISOA (Operai agricoli art. 64).

    Attributes:
        top_up: Share of the daily contractual wage the employer pays (10%).
        divisor: Days the monthly wage is of (26).
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    top_up: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    divisor: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance
