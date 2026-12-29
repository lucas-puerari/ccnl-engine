"""Pay of an intermittent worker a CCNL pays by the hour worked.

CCNL Studi professionali, art. 58 a): "La retribuzione corrisposta al
lavoratore intermittente per la prestazione effettuata è su base oraria e si
ottiene dividendo per 170 la retribuzione base", to which "possono essere
aggiunti e pagati direttamente nel mese [...], in proporzione, i ratei delle
mensilità aggiuntive, le ferie e i permessi retribuiti".
"""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["IntermittentPay"]


class IntermittentPay(BaseModel):
    """The hourly pay of the lavoro intermittente (D.Lgs. 81/2015 art. 13).

    The worker is paid the monthly pay over the hourly divisor for each hour
    worked and, on the same hours, the share of the extra months, the ferie
    and the permits the CCNL gives to a whole month: the run accrues none of
    them.

    Attributes:
        role: Role code (``Employment.roles``) of the intermittent worker.
        ferie_months: Monthly pays the ferie of a year are worth (22 of 22 or
            26 of 26 working days: one).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    ferie_months: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance
