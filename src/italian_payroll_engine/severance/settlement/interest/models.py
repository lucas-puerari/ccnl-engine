"""The interest a CCNL owes on a TFR paid late."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.termination.notice.rules import add_months
from italian_payroll_engine.types import present

__all__ = ["LateTfrInterest"]


class LateTfrInterest(BaseModel):
    """The term of the TFR and the interest of a later payment.

    Commercio art. 255: the TFR is paid "non oltre 45 giorni dalla data di
    cessazione del rapporto di lavoro"; "in caso di ritardo dovuto a cause non
    imputabili al lavoratore, sarà corrisposto dalla scadenza [...] un
    interesse del 2% superiore al tasso ufficiale di sconto".

    Attributes:
        within_days: Calendar days after the end of the employment; ``None``
            when the CCNL counts months.
        within_months: Months after it (UNEBA art. 76: "entro tre mesi dalla
            data di cessazione del servizio"), in place of the days.
        legal_from_end: Whether a TFR paid past the term owes the legal
            interest from the day the employment ended, and not the official
            rate from the term (same article: "l'interesse legale con
            decorrenza dal giorno dell'effettiva cessazione del servizio").
        points: Points added to the rate, as a fraction.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    within_days: int | None = Field(default=None, ge=1)
    within_months: int | None = Field(default=None, ge=1)
    legal_from_end: bool = False
    points: Decimal = Field(ge=0, le=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_term(self) -> Self:
        if (self.within_days is None) == (self.within_months is None):
            msg = "the term of the TFR is in days or in months"
            raise ValueError(msg)
        return self

    def term(self, ended_on: date) -> date:
        """Return the last day the TFR of an employment is paid in time.

        Returns:
            The day the days, or the months, after ``ended_on`` run out.
        """
        if self.within_months is not None:
            return add_months(ended_on, self.within_months)
        return ended_on + timedelta(days=present(self.within_days))
