"""The interest a CCNL owes on a TFR paid late."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["LateTfrInterest"]


class LateTfrInterest(BaseModel):
    """The term of the TFR and the interest of a later payment.

    Commercio art. 255: the TFR is paid "non oltre 45 giorni dalla data di
    cessazione del rapporto di lavoro"; "in caso di ritardo dovuto a cause non
    imputabili al lavoratore, sarà corrisposto dalla scadenza [...] un
    interesse del 2% superiore al tasso ufficiale di sconto".

    Attributes:
        within_days: Calendar days after the end of the employment.
        points: Points added to the official rate, as a fraction.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    within_days: int = Field(ge=1)
    points: Decimal = Field(ge=0, le=1)
    provenance: RuleProvenance
