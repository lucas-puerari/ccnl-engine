"""The sickness limits of a vertical part time in agreed working days.

Unimatica-Confapi art. 27, declaration on record (text signed on 9 July
2018, p. 26): "Per i lavoratori con contratto di lavoro a tempo parziale di
tipo verticale il periodo di conservazione del posto di lavoro in caso di
malattia [...] è trasformato in giornate lavorative per n° 325 gg. in caso di
prestazione su 5 gg., e di 390 gg. in caso di prestazione su 6 gg.", with 129
or 154 days in place of 180 and 86 or 103 in place of 120 for the pay, all
"riproporzionando le durate predette attraverso l'applicazione della
percentuale di rapporto tra l'orario di lavoro individuale e l'orario di
lavoro pieno".
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.provenance.source.rule.models import RuleProvenance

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
    """The limits of a vertical part time, for each length of the week.

    Attributes:
        weeks: One entry per length of the full-time week, five days first.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weeks: tuple[VerticalWeek, VerticalWeek]
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _both_weeks(self) -> Self:
        if [w.week_days for w in self.weeks] != [5, 6]:
            msg = "vertical limits need the week of 5 days, then the one of 6"
            raise ValueError(msg)
        return self
