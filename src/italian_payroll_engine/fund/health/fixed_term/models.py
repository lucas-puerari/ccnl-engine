"""The fixed terms a permanent-only fund admits on the worker's request."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FixedTermOptIn"]


class FixedTermOptIn(BaseModel):
    """A fixed term a permanent-only fund enrols on the worker's request.

    Turismo art. 163 c. 3 (ipotesi 5 luglio 2024, p. 47): "E' consentita
    l'iscrizione di lavoratori dipendenti assunti con contratto a tempo
    determinato di durata iniziale superiore a tre mesi, a condizione che
    il lavoratore ne faccia richiesta al datore di lavoro per iscritto
    all'atto dell'assunzione, assumendo a proprio carico l'intero onere
    relativo ai periodi dell'anno non lavorati ed autorizzando la trattenuta
    del relativo importo dalle competenze di fine rapporto."

    Attributes:
        initial_months_over: Months the initial term must exceed.
        idle_months_charged: Whether the worker bears the whole monthly
            contribution, employer and worker shares, of the months of the
            calendar year after the end, withheld in the run of the end.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    initial_months_over: int = Field(ge=0)
    idle_months_charged: bool = False
    provenance: RuleProvenance
