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

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.training.models import TrainingExtension

__all__ = ["FixedTermEnd", "FixedTermResignation"]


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


class FixedTermResignation(BaseModel):
    """The notice of a fixed-term worker who resigns before the term.

    Pelli art. 31 (definitive text of 22 December 2023, PDF p. 55): "In
    caso di risoluzione anticipata del contratto a termine [...] ad opera
    del lavoratore, trovano applicazione gli Artt. 81, 89 e 98 [...] in
    materia di preavviso. Per i lavoratori con qualifica di operaio è
    confermato il preavviso di una settimana lavorativa".

    Attributes:
        bands: Bands taken before those of the CCNL (the operai week);
            empty when the CCNL bands hold for every worker.
        within_term: Whether the notice never runs past the term of the
            contract (Alimentari PMI art. 58: the terms "comunque non
            potranno superare il periodo intercorrente tra la data delle
            dimissioni e la scadenza del contratto").
        training_extensions: The extensions of this notice in place of
            those of the CCNL (Tessile PMI art. 30: "sono ridotte alla
            metà"); ``None`` when the clause leaves them as they are.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[NoticeBand, ...] = ()
    within_term: bool = False
    training_extensions: tuple[TrainingExtension, ...] | None = None
    provenance: RuleProvenance
