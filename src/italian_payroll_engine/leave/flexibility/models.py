"""Permits a flexible working time adds to the worker.

Studi professionali art. 92: the weekly hours may be averaged over six
months; a worker whose week goes over the normal hours earns "un
incremento dei permessi retribuiti" of 30 minutes a week up to 44 hours and
of 60 minutes over 44 and up to 48, not absorbed by other reductions; the
hours not taken are "pagate con la maggiorazione prevista per le ore di
straordinario [...] entro e non oltre il sesto mese successivo a quello
corrispondente il termine del programma annuale di flessibilità".
"""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["FlexibilityBand", "FlexibilityPermits", "FlexibilitySchedule"]

_MINUTES = Decimal(60)
_ZERO = Decimal(0)


class FlexibilityBand(BaseModel):
    """The permit a week earns up to a number of hours worked.

    Attributes:
        up_to_hours: Hours worked in the week the band reaches, included.
        minutes: Minutes of permit the week earns; 0 for a programme that owes
            none.
        programme_weeks: Weeks a year of the programme, when they tell it
            from another of the same hours; ``None`` when they do not.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    up_to_hours: Decimal = Field(gt=0)
    minutes: Decimal = Field(ge=0)
    programme_weeks: int | None = Field(default=None, ge=1)

    def of_programme(
        self, worked: Decimal, hours: Decimal | None, weeks: int | None
    ) -> bool:
        """Return whether the band can be the one of a week of ``worked`` hours.

        Returns:
            ``True`` when the band reaches the week and is of the stated
            ``hours`` and ``weeks`` of the programme, those stated.
        """
        return (
            worked <= self.up_to_hours
            and hours in {None, self.up_to_hours}
            and (weeks is None or self.programme_weeks in {None, weeks})
        )


class FlexibilitySchedule(BaseModel):
    """Limits of a flexible schedule with low and high periods (AIOP/ARIS Art. 18).

    Attributes:
        minimum_weekly_hours: Shortest scheduled week.
        maximum_high_months: Maximum total duration of the above-normal periods.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    minimum_weekly_hours: Decimal = Field(gt=0)
    maximum_high_months: int = Field(ge=1, le=12)


class FlexibilityPermits(BaseModel):
    """The permits of a yearly programme of flexibility.

    Attributes:
        normal_weekly_hours: Normal hours of the week; a week over them
            earns the permit of its band.
        bands: Bands by hours worked, in ascending order; a week over the
            last band earns nothing (beyond the regime).
        by_programme: Whether the band is the one of the programme agreed
            for the year (Commercio FIMAA protocol art. 5: point 1 up to 44
            hours, point 2 up to 48) and not of the hours of the week.
        calendar_year: Whether the permits are of the calendar year of the week
            and not of the year of the programme (Commercio arts. 141-142: an
            increase of the "monte ore annuo dei permessi retribuiti di cui
            all'art. 161").
        payout_months_after: Months after the last month of the programme
            year whose pay settles the hours not taken.
        premium_band: Code of the overtime band whose premium the hours
            not taken are paid with; ``None`` for no premium.
        schedule: Limits and a grade-dependent normal week for a planned
            annual schedule; absent where only accrued permits are modelled.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    normal_weekly_hours: Decimal = Field(gt=0)
    bands: tuple[FlexibilityBand, ...] = Field(min_length=1)
    by_programme: bool = False
    calendar_year: bool = False
    payout_months_after: int = Field(ge=0, le=12)
    premium_band: str | None = None
    schedule: FlexibilitySchedule | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _ascending(self) -> Self:
        limits = [b.up_to_hours for b in self.bands]
        if limits != sorted(limits) or limits[0] <= self.normal_weekly_hours:
            msg = "flexibility bands must ascend above the normal weekly hours"
            raise ValueError(msg)
        return self

    def programme_month(self, stated: int | None) -> int | None:
        """Return the first month of the year the permits belong to.

        Returns:
            January for permits of the calendar year, else the ``stated``
            month of the programme.
        """
        return 1 if self.calendar_year else stated

    def candidates(
        self, worked: Decimal, hours: Decimal | None = None, weeks: int | None = None
    ) -> tuple[FlexibilityBand, ...]:
        """Return the bands a week of ``worked`` hours can earn the permit of.

        Args:
            worked: Hours worked in the week.
            hours: Weekly limit of the programme, ``None`` when not stated.
            weeks: Weeks a year of the programme, ``None`` when not stated.

        Returns:
            The bands of the programmes stated that reach the week; none up
            to the normal hours.
        """
        if worked <= self.normal_weekly_hours:
            return ()
        return tuple(b for b in self.bands if b.of_programme(worked, hours, weeks))

    def hours_for(
        self, worked: Decimal, hours: Decimal | None = None, weeks: int | None = None
    ) -> Decimal:
        """Return the permit hours a week of ``worked`` hours earns.

        Returns:
            The minutes of the first of :meth:`candidates`, in hours; 0
            without one.
        """
        found = self.candidates(worked, hours, weeks)
        return found[0].minutes / _MINUTES if found else _ZERO

    def needs_programme(
        self, worked: Decimal, hours: Decimal | None = None, weeks: int | None = None
    ) -> bool:
        """Return whether what is not stated changes what the week earns.

        Returns:
            ``True`` for a CCNL that sets the permit ``by_programme`` and a
            week two programmes of different permits can be of.
        """
        found = self.candidates(worked, hours, weeks)
        return self.by_programme and len({b.minutes for b in found}) > 1
