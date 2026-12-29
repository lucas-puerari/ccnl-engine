"""Model of the reduced INPS indemnity of a hospital stay."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HospitalReduction"]


class HospitalReduction(BaseModel):
    """The indemnity INPS pays a worker without dependants in hospital.

    Attributes:
        share: Fraction of the ordinary indemnity paid on the days of the
            stay, the day of the discharge excluded.
        provenance: Source and status of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=Decimal(0), lt=Decimal(1))
    provenance: RuleProvenance
