"""What a CCNL pays the waiting staff paid by the service percentage."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ServicePercentage"]


class ServicePercentage(BaseModel):
    """The staff paid by the service percentage and what they are paid apart.

    Pubblici esercizi, arts. 157 c. 2 and 166-179: the percentage takes the
    place of the paga base and of the contingenza; the days and hours not
    worked are paid on the table pay of the level.

    Attributes:
        role: Code of the worker's role (``Employment.roles``).
        night_role: Role of the same staff in the night venues, whose
            percentage holds the supplement of the ordinary night work
            (art. 270 c. 2).
        daily_divisor: Days of a monthly pay, for a day paid on the table
            (art. 159: 26).
        fourteenth_share: Share of a monthly pay the quattordicesima is
            (art. 178: 0.70).
        provenance: The clause of the pay.
        fourteenth_provenance: The clause of the share.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str
    night_role: str
    daily_divisor: Decimal = Field(gt=0)
    fourteenth_share: Decimal = Field(gt=0, lt=1)
    provenance: RuleProvenance
    fourteenth_provenance: RuleProvenance
