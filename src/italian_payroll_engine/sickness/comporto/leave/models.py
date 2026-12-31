"""The leave a CCNL stops on the sick days past the comporto.

Informatica Unimatica art. 68 (operai): "Si computano come servizio, agli effetti
della maturazione del diritto alle ferie, i periodi di assenza: per malattia ed
infortunio nei limiti della conservazione del posto".  The four weeks of the law
mature in any sickness (D.Lgs. 66/2003 art. 10, art. 7 Directive 2003/88/EC as read
by the Court of Justice, C-350/06): the clause reaches the days above them.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["LeavePastComporto"]


class LeavePastComporto(BaseModel):
    """What stops maturing on the sick days past the comporto.

    Attributes:
        ferie_categories: Categories whose ferie above the four weeks of the law
            stop on every day past the comporto; empty for none.
        disability_days: Whether the days a certified disability adds stop the
            ferie above the four weeks and the permits, for every category.
        permits: Whether the permits stop on every day past the comporto, for
            every category (Unionchimica art. 45 A: "agli effetti di tutti gli
            istituti contrattuali entro i limiti della conservazione del posto").
        ferie_in_fifths: Whether a day of ferie is a fifth of the week however many
            days it is worked on, so that the four weeks are 20 of them on a
            six-day week too (Unionchimica art. 21: "La giornata è pari ad un
            quinto dell'orario medio settimanale").
        provenance: The clauses.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ferie_categories: frozenset[WorkerCategory] = frozenset()
    disability_days: bool = False
    disability_stops_extra_months: bool = False
    permits: bool = False
    ferie_in_fifths: bool = False
    provenance: RuleProvenance
