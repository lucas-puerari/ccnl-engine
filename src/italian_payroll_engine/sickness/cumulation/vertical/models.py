"""The sickness limits of a vertical part time in agreed working days.

Unimatica-Confapi art. 27, declaration on record (text signed on 9 July
2018, p. 26): "Per i lavoratori con contratto di lavoro a tempo parziale di
tipo verticale il periodo di conservazione del posto di lavoro in caso di
malattia [...] è trasformato in giornate lavorative per n° 325 gg. in caso di
prestazione su 5 gg., e di 390 gg. in caso di prestazione su 6 gg.", with 129
or 154 days in place of 180 for the whole pay, all
"riproporzionando le durate predette attraverso l'applicazione della
percentuale di rapporto tra l'orario di lavoro individuale e l'orario di
lavoro pieno".
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["VerticalLimits", "VerticalWeek"]


class VerticalWeek(BaseModel):
    """The limits of a full time, in working days of a week of so many days.

    Attributes:
        week_days: Working days of the full-time week, 5 or 6.
        full_pay_days: Days paid whole.
        reduced_days: Days paid at the reduced rate after them.
        comporto_days: Days the job is kept.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    week_days: int = Field(ge=5, le=6)
    full_pay_days: int = Field(ge=1)
    reduced_days: int = Field(ge=1)
    comporto_days: int = Field(ge=1)

    @model_validator(mode="after")
    def _pay_within_comporto(self) -> Self:
        if self.full_pay_days + self.reduced_days > self.comporto_days:
            msg = "the days paid must be within the comporto"
            raise ValueError(msg)
        return self


class VerticalLimits(BaseModel):
    """The limits of a vertical part time: a table, a cap or the days worked.

    Attributes:
        weeks: One entry per length of the full-time week, five days first;
            ``None`` with one of the others.
        year_share: The longest comporto, as a share of the year, for a CCNL that
            keeps the calendar days of the full time (Chimica art. 3 D 16: "non
            potrà superare l'80% della prestazione annua concordata").
        days_worked: Whether the calendar days of the full time, those paid
            whole and those the job is kept, are cut to the share of the days
            worked (Poste art. 23 XIII: "il periodo di comporto verrà
            riproporzionato in relazione alle giornate di prestazione
            lavorativa pattuita").
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weeks: tuple[VerticalWeek, VerticalWeek] | None = None
    year_share: Decimal | None = Field(default=None, gt=0, le=1)
    days_worked: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _both_weeks(self) -> Self:
        stated = (self.weeks is not None, self.year_share is not None, self.days_worked)
        if sum(stated) != 1:
            msg = "give the weeks or the share of the year or the days worked"
            raise ValueError(msg)
        if self.weeks is not None and [w.week_days for w in self.weeks] != [5, 6]:
            msg = "vertical limits need the week of 5 days, then the one of 6"
            raise ValueError(msg)
        return self
