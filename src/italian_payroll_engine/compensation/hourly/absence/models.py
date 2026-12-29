"""Percentages on the normal hours of the days of absence of a worker.

The CCNL edilizia keeps the percentages of the operai paid by the hour
during sickness and injury: the 18.5% of ferie and gratifica natalizia
accrues with the Cassa Edile "anche durante l'assenza dal lavoro per
malattia anche professionale o per infortunio sul lavoro nei limiti della
conservazione del posto", on "l'orario normale di lavoro effettuato dal
cantiere durante l'assenza", at the rates of the Allegato on the
withholdings (18.5% gross and 14.2% net in sickness, 7.4% and 5.7% on
injury days 4 to 90, 4.6% and 3.6% from day 91); the 4.95% of the riposi
annui is paid on the carenza of a short illness and around the injury day.
The text of Confapi Aniem adds the maternity leave (Art. 18: "e per congedo
di maternità").
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["AbsenceBand", "AbsencePercentage"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class AbsenceBand(BaseModel):
    """Rate of a percentage on the days of an absence from ``day_from``.

    Attributes:
        day_from: First day of the band: the episode day of an illness
            (from 1, a relapse continuing its count), the day from the
            injury (the injury day is 0) or from the start of the leave (0).
        day_until: First day past the band; ``None`` for no end.
        rate: Share of the hourly base paid or earned on its hours.
        net_rate: Share of the base accrued with the Cassa Edile and
            withheld from the pay; set for a ``cassa_edile`` percentage.
        max_episode_days: Longest illness the band applies to, its
            relapses counted; ``None`` for any.
        in_probation: Whether the CCNL owes the band to the "operaio", on
            trial too, where the pay of the illness is of who is past the
            probation (Edilizia art. 26, the 4.95% of the waiting days).

    Raises:
        ValueError: When a rate is outside [0, 1], the net rate exceeds
            the rate or the band is empty.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=0)
    day_until: int | None = None
    rate: Decimal = Field(ge=0, le=1)
    net_rate: Decimal | None = Field(default=None, ge=0, le=1)
    max_episode_days: int | None = Field(default=None, ge=1)
    in_probation: bool = False

    @model_validator(mode="after")
    def _check(self) -> Self:
        if self.day_until is not None and self.day_until <= self.day_from:
            msg = "an absence band ends after it starts"
            raise ValueError(msg)
        if self.net_rate is not None and self.net_rate > self.rate:
            msg = "an absence band nets no more than its rate"
            raise ValueError(msg)
        return self

    def holds(self, index: int, length: int | None) -> bool:
        """Return whether the band applies to day ``index`` of an absence.

        Returns:
            Whether ``index`` is within the band and the absence, of
            ``length`` days, is not longer than ``max_episode_days``; an
            absence without a length (an injury) is held only by a band
            without that limit.
        """
        within = self.day_from <= index and (
            self.day_until is None or index < self.day_until
        )
        limit = self.max_episode_days
        short = limit is None or (length is not None and length <= limit)
        return within and short


class AbsencePercentage(BaseModel):
    """A percentage on the normal hours of the days of absence.

    Each sick day within the comporto, each day of the inability after a work
    injury and each day of a maternity leave that is a working day of the week
    and not a national holiday takes the hours of a normal day:
    ``weekly_hours`` (the worker's contracted hours, else
    ``standard_weekly_hours``) over ``week_days``
    (``Employment.full_time_week_days``, else the clause's). A day takes the
    rate of the first band that holds it.

    Attributes:
        sickness: Bands of the sick days.
        injury: Bands of the days from a work injury.
        maternity: Bands of the days of a compulsory maternity leave.
        standard_weekly_hours: Normal weekly hours of the CCNL.
        week_days: Working days of the normal week of the CCNL.
        provenance: Source of the clause.

    Raises:
        ValueError: Without any band.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    sickness: tuple[AbsenceBand, ...] = ()
    injury: tuple[AbsenceBand, ...] = ()
    maternity: tuple[AbsenceBand, ...] = ()
    standard_weekly_hours: Decimal = Field(gt=0)
    week_days: int = Field(ge=1, le=7)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check(self) -> Self:
        if not self.bands:
            msg = "an absence percentage needs a band"
            raise ValueError(msg)
        return self

    @property
    def bands(self) -> tuple[AbsenceBand, ...]:
        """Every band of the clause, sickness first."""
        return self.sickness + self.injury + self.maternity
