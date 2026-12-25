"""The bands of the sick-pay integration: by day of an episode, by seniority."""

from __future__ import annotations

import math
from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.sickness.window.rules import day_after_months

__all__ = [
    "ContractShareComporto",
    "SicknessDayBand",
    "SicknessSeniorityBand",
    "SicknessTermBand",
]

#: Days of a contractual month, as in the bands of the CCNL that use it.
_MONTH = 30


class SicknessDayBand(BaseModel):
    """One day-gated sick-pay integration band of an episode.

    The days of an episode (relapses continuing it) from ``day_from`` up to
    ``day_until`` (exclusive) take ``integration_rate``, e.g. Commercio
    Art. 187: 75% from day 4 to day 20, 100% from day 21.

    Attributes:
        day_from: First episode day of the band (1-indexed).
        day_until: First episode day past the band; ``None`` is open-ended.
        integration_rate: Target fraction of the daily pay of the band.
        gross_basis: On a ``net_basis`` rule, the band is of the gross pay.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    day_until: int | None = Field(default=None, ge=2)
    integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    gross_basis: bool = False

    def holds(self, index: int) -> bool:
        """Return whether episode day ``index`` falls in the band.

        Returns:
            ``True`` from :attr:`day_from` up to :attr:`day_until`.
        """
        return self.day_from <= index and (
            self.day_until is None or index < self.day_until
        )


class SicknessSeniorityBand(BaseModel):
    """Sick-pay entitlement of the workers of one seniority band.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies; ``0`` for the first band.
        full_pay_days: Calendar days of the treatment chain paid at
            :attr:`SicknessRules.full_pay_integration_rate`; the later days
            are paid at :attr:`SicknessCumulation.reduced_integration_rate`.
        comporto_days: Calendar days of sickness within the window the job
            is kept for (comporto breve); the days past it are outside what
            the CCNL integrates.
        window_months: Months of the window of the band, when the CCNL
            counts each band over its own (Logistica Confetra art. 63 c. 8:
            24 months up to 5 years of seniority, 30 above); ``None`` takes
            :attr:`SicknessCumulation.window_years`.
        window_days: Days of the window of the band, counted back from the
            day, that day included, in place of months (Autostrade art. 21
            c. 8: "nei 547 giorni continuativi precedenti").
        pay_window_months: Months of the window the full and reduced pay
            are counted over, shorter than the comporto's (Energia art. 47:
            "5,5 mensilità nell'arco di 9 mesi consecutivi", comporto 9 mesi
            in un anno); ``None`` counts them over the comporto window.
        steps: Rates of the days of the count past the full-pay days, by
            day of the count (PA comparti: 90% for the next 3 months, 50%
            for the next 6); a day in no step takes
            :attr:`SicknessCumulation.reduced_integration_rate`.
        serious_comporto_days: Comporto of a serious illness the CCNL
            extends (Concia art. 60 B: 2, 3, 4 months more), ``None``
            when it does not.
        serious_full_pay_days: Full-pay days within the same window when
            the serious comporto applies (Poste Art. 41 II: 730).
        serious_steps: The ``steps`` of an illness eligible for
            ``serious_full_pay_days``, in place of the ordinary ones
            (Laterizi 2025 art. 33: 8 months at 100%, then 6 at 50%).
        single_comporto_days: Comporto of one illness and the relapses it
            continues, shorter than the window's (Orafi art. 35: 183 of 274);
            a serious illness reaches ``serious_comporto_days`` if longer.
        extra_steps: Rates of the days of the comporto count past
            ``single_comporto_days``, by day of the count (Edilizia art. 66:
            the three months several illnesses add, 'l'intero trattamento
            economico per il primo mese e del 50% per i mesi restanti'): a
            day of an extra step takes its rate, not the one of its illness.
        full_pay_months: ``full_pay_days`` in calendar months, for a single
            illness in the window (Commercio protocol 1 art. 12: 5 months);
            stated with ``window_months`` and one of the two below or both.
        comporto_months: ``comporto_days`` in calendar months, likewise.
        treatment_months: The end of the last of the ``steps`` in calendar
            months from the first day of the illness, where the comporto does
            not end them (Logistica art. 63 A cc. 7 and 12: 3 months in full
            and 5 at half, a comporto of 245 days).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    full_pay_days: int = Field(ge=1)
    comporto_days: int = Field(ge=1)
    serious_comporto_days: int | None = Field(default=None, ge=1)
    serious_full_pay_days: int | None = Field(default=None, ge=1)
    single_comporto_days: int | None = Field(default=None, ge=1)
    window_months: int | None = Field(default=None, ge=1)
    window_days: int | None = Field(default=None, ge=1)
    pay_window_months: int | None = Field(default=None, ge=1)
    steps: tuple[SicknessDayBand, ...] = ()
    serious_steps: tuple[SicknessDayBand, ...] = ()
    extra_steps: tuple[SicknessDayBand, ...] = ()
    full_pay_months: int | None = Field(default=None, ge=1)
    comporto_months: int | None = Field(default=None, ge=1)
    treatment_months: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _months_together(self) -> Self:
        end = self.comporto_months or self.treatment_months
        stated = {self.full_pay_months is None, end is None}
        if len(stated) > 1 or (end and self.window_months is None):
            msg = (
                "full_pay_months goes with comporto_months or treatment_months, "
                "and window_months"
            )
            raise ValueError(msg)
        if self.treatment_months and not (self.steps and self.steps[-1].day_until):
            msg = "treatment_months is the end of the last of the steps"
            raise ValueError(msg)
        return self

    def by_calendar(self, first: date) -> Self:
        """Return the band of a single illness that starts on ``first``.

        Returns:
            The band with the full pay, the comporto and the steps that start
            or end with them on the days of the calendar months.  A comporto
            in days keeps its own.
        """

        def days(months: int) -> int:
            return (day_after_months(first, months) - first).days

        full, comporto = days(self.full_pay_months or 0), self.comporto_days
        if self.comporto_months:
            comporto = days(self.comporto_months)
        moved = {self.full_pay_days + 1: full + 1, self.comporto_days + 1: comporto + 1}
        if self.treatment_months:
            last = self.steps[-1].day_until or 0
            moved[last] = days(self.treatment_months) + 1
        steps = tuple(
            step.model_copy(
                update={
                    "day_from": moved.get(step.day_from, step.day_from),
                    "day_until": moved.get(step.day_until or 0, step.day_until),
                }
            )
            for step in self.steps
        )
        return self.model_copy(
            update={"full_pay_days": full, "comporto_days": comporto, "steps": steps}
        )

    @model_validator(mode="after")
    def _extra_steps_after_single(self) -> Self:
        single = self.single_comporto_days
        if self.extra_steps and (
            single is None or any(s.day_from <= single for s in self.extra_steps)
        ):
            msg = "extra_steps must start after the single_comporto_days"
            raise ValueError(msg)
        return self

    def extra_rate(self, count: int) -> Decimal | None:
        """Return the rate of comporto day ``count`` in an extra step, if any.

        Returns:
            The rate of the first extra step holding ``count``, ``None``
            otherwise.
        """
        return next(
            (s.integration_rate for s in self.extra_steps if s.holds(count)), None
        )

    @model_validator(mode="after")
    def _steps_after_full_pay(self) -> Self:
        if any(step.day_from <= self.full_pay_days for step in self.steps):
            msg = (
                f"steps must start after the {self.full_pay_days} full-pay days; "
                f"got {[step.day_from for step in self.steps]}"
            )
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _serious_steps_after_serious_full_pay(self) -> Self:
        full = self.serious_full_pay_days
        if self.serious_steps and (
            full is None or any(s.day_from <= full for s in self.serious_steps)
        ):
            msg = "serious_steps must start after the serious_full_pay_days"
            raise ValueError(msg)
        return self

    def step_rate(self, count: int, *, serious: bool = False) -> Decimal | None:
        """Return the rate of day ``count`` of the count, if a step holds it.

        Args:
            count: The day of the count.
            serious: Whether the illness takes the serious full-pay days,
                and so the ``serious_steps`` when the band has any.

        Returns:
            The rate of the first step holding ``count``, ``None`` otherwise.
        """
        steps = self.serious_steps if serious and self.serious_steps else self.steps
        return next((s.integration_rate for s in steps if s.holds(count)), None)


class ContractShareComporto(BaseModel):
    """Comporto of a fixed-term contract as a part of its planned length.

    Autoscuole art. 41 c. 14: "complessivamente pari ad un terzo della durata
    del contratto a termine con un minimo di 60 giorni"; the pay of the
    company "cessa alla scadenza del periodo di comporto".

    Attributes:
        divisor: The part, as the number the length is divided by (3).
        minimum_days: Days of the comporto at least.
        maximum_months: Months of the comporto at most (Unionchimica art. 3:
            "un quarto della durata del contratto, fino a un massimo di 6
            mesi di comporto"); ``None`` without a limit.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    divisor: int = Field(ge=1)
    minimum_days: int = Field(ge=1)
    maximum_months: int | None = Field(default=None, ge=1)
    provenance: RuleProvenance

    def counted(self, months: int) -> int:
        """Return the months of a contract of ``months`` the part is taken of.

        Returns:
            At most those that give ``maximum_months`` of comporto.
        """
        if self.maximum_months is None:
            return months
        return min(months, self.maximum_months * self.divisor)

    def part(self, days: int) -> int:
        """Return the comporto of a contract of ``days``.

        Returns:
            The part, a fraction as a whole day, at least the minimum.
        """
        return max(self.minimum_days, math.ceil(days / self.divisor))

    def days(self, months: int) -> int:
        """Return the comporto of a contract of ``months``.

        Returns:
            :meth:`part` of its months of 30 days.
        """
        return self.part(self.counted(months) * _MONTH)


class SicknessTermBand(SicknessSeniorityBand):
    """Sick pay and comporto of a short contract, by its planned length.

    Chimica art. 40 B-C: "Nel caso di contratti di lavoro di durata
    prevista fino a tre anni e di apprendistato", 60, 90, 120, 150 days of
    comporto for contracts up to 9 months, 1, 2 and 3 years, and 30, 45,
    60, 75 days of full pay with as many at half.

    Attributes:
        term_months_until: The band holds a contract of at most these
            months (``SicknessWorker.contract_months``).
    """

    term_months_until: int = Field(ge=1)
