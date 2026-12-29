"""The CCNL rule that pays a worker called back after the working hours."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["CallBack"]


class CallBack(BaseModel):
    """Normal hours a sudden call adds to the overtime it is answered with.

    Attributes:
        day_hours: Hours at the normal hourly pay for work done by day.
        night_hours: The same for work done at night.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_hours: Decimal = Field(gt=0)
    night_hours: Decimal = Field(gt=0)
    provenance: RuleProvenance
