"""The yearly allowance a CCNL allows in place of the clause premiums."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ElasticAllowance"]


class ElasticAllowance(BaseModel):
    """A yearly allowance agreed in place of the premiums of the clauses.

    Turismo art. 76 c. 2 (CCNL of 20 February 2010, p. 99): "In alternativa
    alle maggiorazioni dell'1,5% previste dai precedenti articoli 74 e 75, a
    fronte dell'applicazione di clausole flessibili e/o elastiche le parti
    interessate possono concordare un'indennità annuale in ogni caso pari ad
    almeno 120 euro non cumulabili, da corrispondere per quote mensili."

    Attributes:
        minimum_yearly: The least yearly amount the parties may agree.
        band_rates: The rate each overtime band of the clauses takes when
            the allowance is agreed, by band code (the premium it replaces
            taken out).
        tfr_relevant: Whether the monthly quota enters the TFR base.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    minimum_yearly: Decimal = Field(gt=0)
    band_rates: dict[str, Decimal] = Field(min_length=1)
    tfr_relevant: bool = True
    provenance: RuleProvenance
