"""The CCNL clause that pays a fixed-term contract ended before its term.

CCNL Turismo of 20 February 2010, art. 211 c. 1: "Nel contratto a tempo
determinato o di stagione, ove il dipendente venga licenziato senza
giustificato motivo o per effetto di chiusura dell'azienda per colpa e fatto
dell'imprenditore, durante il periodo di stagione, avrà diritto ad un
indennizzo pari all'ammontare della retribuzione che gli sarebbe spettata
dal giorno del licenziamento al termine del periodo di ingaggio, meno le
somme già percepite."

CCNL Pubblici esercizi of 8 February 2018, art. 97 c. 1, the same pay for an
"ingiustificata risoluzione anticipata del contratto a termine", and art. 96
c. 1, half of it when the employer of a seasonal business "per giusta causa,
sia costretto a chiudere anticipatamente l'esercizio o a ridurre il
personale".  Its special parts for the stabilimenti balneari (art. 241 c. 1)
and the alberghi diurni (art. 255 c. 1) owe the same half without naming a
seasonal business.
"""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["FixedTermEnd"]


class FixedTermEnd(BaseModel):
    """The indemnity of a fixed-term contract ended before its term.

    A dismissal without just cause pays the whole pay left to the term
    (``FixedTerm.term_ends_on``).

    Attributes:
        closure_share: Share of that pay owed when a seasonal business
            (option ``seasonal_business`` ``seasonal``) closes early or
            reduces its staff for just cause: a dismissal with just cause on
            the ground of a closure or of a justified reason (Pubblici
            esercizi art. 96 c. 1: "la metà"); ``None`` when the CCNL owes
            nothing for it.
        closure_subsectors: Sub-sectors owed ``closure_share`` by any
            business, seasonal or not.
        worker_owes: Source of the clause by which the worker owes the
            employer the same indemnity (:mod:`.debt.rules`; Turismo arts. 211
            and 262 cc. 2-3); ``None`` when the CCNL has none.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    closure_share: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    closure_subsectors: tuple[str, ...] = ()
    worker_owes: RuleProvenance | None = None
    provenance: RuleProvenance
