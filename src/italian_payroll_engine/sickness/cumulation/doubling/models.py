"""The short absences the sick-pay and comporto counts add once more.

Carta Assocarta and Unimatica-Confapi (CCNL of the PMI of communication and
informatics, art. 70 point 4) have the same words: "I periodi di assenza non
superiori a 3 giorni vengono computati in misura doppia ai fini del
raggiungimento dei limiti del periodo di comporto e del trattamento
economico.  Sono fatti salvi i primi 4 eventi nell'ambito del periodo di
comporto.  Ai fini di cui sopra non vengono considerate le assenze dovute a
ricovero ospedaliero, compreso il day hospital e a trattamenti terapeutici
ricorrenti connessi a gravi documentate malattie".

The four events are read as the first four short absences of the window that
ends on the day, the subject of the sentence before; an absence with a stated
hospital stay or therapy day is not one of them.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ShortAbsenceDoubling"]


class ShortAbsenceDoubling(BaseModel):
    """The short absences both counts add once more.

    Attributes:
        max_days: Calendar days of an absence that is short.
        exempt_events: Short absences of the window counted once, the
            earliest first.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_days: int = Field(ge=1)
    exempt_events: int = Field(ge=0)
    provenance: RuleProvenance
