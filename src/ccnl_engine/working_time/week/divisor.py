"""The hourly divisor of a normal week other than the CCNL's."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["WeekDivisor"]


class WeekDivisor(BaseModel):
    """The hourly divisor of a normal week other than the one of the CCNL divisor.

    Commercio art. 211: 168 for a normal week of 40 hours, 182 for 42, 195
    for 45; the CCNL divisor is the first, this the others.  A week may
    have half hours (Distribuzione cooperativa art. 187: 167 for 38.5).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weekly_hours: Decimal = Field(gt=Decimal(0))
    divisor: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance
