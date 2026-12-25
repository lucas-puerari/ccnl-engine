"""The indemnity of a worker who leaves when the firm changes owner."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["OwnershipChange"]


class OwnershipChange(BaseModel):
    """What a CCNL owes a worker who resigns after a change of ownership.

    Chimica affini PMI art. 49 (CCNL 17 December 2009, PDF p. 246): the
    quadri have "in caso di trasferimento di proprietà dell'azienda, un
    trattamento - aggiuntivo al T.F.R. - pari ad un terzo dell'indennità
    sostitutiva del preavviso spettante in caso di licenziamento, sempre che,
    entro 90 giorni dalla data legale dell'avvenuto cambiamento, procedano alla
    risoluzione del rapporto di lavoro senza effettuazione del preavviso".

    Attributes:
        category: Category of the workers the clause is for.
        within_days: Days from the change the resignation must fall in.
        divisor: What the indemnity of a dismissal is divided by.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    category: WorkerCategory
    within_days: int = Field(ge=1)
    divisor: Decimal = Field(gt=0)
    provenance: RuleProvenance
