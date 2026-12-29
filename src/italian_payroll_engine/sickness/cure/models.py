"""The clause that pays the absence for thermal cures."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ThermalCure"]


class ThermalCure(BaseModel):
    """The sick pay of a cycle of thermal cures.

    Logistica art. 63 E (p. 89): "un ciclo di cure idrotermali nell'anno (per
    un massimo di 2 settimane) [...] il trattamento economico di malattia [...]
    nella misura del 90% della retribuzione".

    Attributes:
        rate: Share of the pay the INPS indemnity is brought up to.
        max_days: Calendar days of the cycle the CCNL pays.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    max_days: int = Field(ge=1)
    provenance: RuleProvenance
