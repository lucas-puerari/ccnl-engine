"""The statutory indemnity of the leave, and the days a CCNL adds to it.

Art. 24 c. 4 D.Lgs. 80/2015: "un'indennità corrispondente all'ultima
retribuzione, con riferimento alle voci fisse e continuative del
trattamento", advanced by the employer as the maternity indemnity and
offset against the INPS contributions; the period carries figurative
contributions.  INPS circ. 65/2016 par. 1 computes it at 100% on the pay of
the pay period before the leave, as art. 23 D.Lgs. 151/2001 does.

A CCNL may add days after the statutory ones, paid by the employer:
Commercio art. 17, "il congedo [...] sarà prorogato per ulteriori 90 giorni
con diritto al pagamento di un'indennità pari al 100% della retribuzione
corrente".
"""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["GenderViolenceRates", "GenderViolenceRules"]

type _Share = Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]


class GenderViolenceRates(BaseModel):
    """The INPS indemnity of the leave of art. 24 D.Lgs. 80/2015.

    Attributes:
        indemnity_rate: _Share of the daily pay INPS pays, 100%.
        daily_divisor: Days the pay of the month before is divided by, 30
            (art. 23 D.Lgs. 151/2001).
        days: Working days of leave INPS pays, 90 (circ. 65/2016 par. 1).
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indemnity_rate: _Share
    daily_divisor: int = Field(ge=1)
    days: int = Field(ge=1)
    provenance: RuleProvenance


class GenderViolenceRules(BaseModel):
    """The days a CCNL adds to the leave after the statutory ones.

    Attributes:
        employer_days: Working days the employer pays after the statutory
            ones; ``None`` for a CCNL that measures them in months.
        employer_months: Calendar months the employer pays, from the first day
            of leave after the statutory ones (Acconciatura art. 61 bis:
            "ulteriori 3 mesi di aspettativa di cui 2 retribuiti"); a whole
            month of leave is a whole month of pay, a part month its days at
            the daily quota of the CCNL.  Exactly one of the two is set.
        employer_rate: _Share of the pay of each such day the employer pays.
        of_minimum: Whether that share is of the minimo tabellare alone
            (Acconciatura art. 61 bis: "pari al 30 % della retribuzione
            tabellare") and not of the whole pay.
        no_accrual: Whether those days accrue no ferie, extra months or TFR
            (Pulizia artigianato art. 12 bis: the indemnity "non ha effetti
            sugli istituti indiretti e differiti").
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer_days: int | None = Field(default=None, ge=1)
    employer_months: int | None = Field(default=None, ge=1)
    employer_rate: _Share
    of_minimum: bool = False
    no_accrual: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        if (self.employer_days is None) == (self.employer_months is None):
            msg = "gender_violence needs either employer_days or employer_months"
            raise ValueError(msg)
        return self

    @property
    def added(self) -> str:
        """The time the CCNL adds, in words."""
        if self.employer_months is None:
            return f"{self.employer_days}"
        return f"{self.employer_months} months"
