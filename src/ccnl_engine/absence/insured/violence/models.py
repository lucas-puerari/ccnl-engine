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
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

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
            ones.
        employer_rate: _Share of the pay of each such day the employer pays.
        no_accrual: Whether those days accrue no ferie, extra months or TFR
            (Pulizia artigianato art. 12 bis: the indemnity "non ha effetti
            sugli istituti indiretti e differiti").
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer_days: int = Field(ge=1)
    employer_rate: _Share
    no_accrual: bool = False
    provenance: RuleProvenance
