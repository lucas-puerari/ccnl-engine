"""What a CCNL pays apart in a sick episode.

The short absences, the carenza by event, the hospital stays and the serious
illnesses.
"""

from datetime import date
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.window.rules import day_after_months

__all__ = [
    "CarenzaByEvent",
    "HospitalStayRule",
    "SeriousIllnessRule",
    "ShortAbsenceReduction",
]

_ONE = Decimal(1)


class ShortAbsenceReduction(BaseModel):
    """Lower pay of the first days of repeated short absences in a year.

    Attributes:
        max_days: Longest absence, in calendar days, that counts as short.
        from_event: First short absence of the calendar year reduced.
        first_days: Days of each reduced absence paid at the reduced rate.
        rates: Rate of the ``from_event``-th short absence, then of each
            later one; the last rate applies to every absence after it.
        counted_year: The calendar year of the absences before this one:
            ``same`` counts the short ones of the year of the absence,
            ``previous`` those of any length of the year before (Legno art.
            76 B: "nel precedente anno solare [...] assenti per un numero
            massimo di 3 volte", so ``from_event`` is 5).
        provenance: Source of the clause, when not that of the sickness rules.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_days: int = Field(ge=1)
    from_event: int = Field(ge=2)
    first_days: int = Field(ge=1)
    rates: tuple[Decimal, ...] = Field(min_length=1)
    counted_year: Literal["same", "previous"] = "same"
    provenance: RuleProvenance | None = None

    def rate_of(self, ordinal: int) -> Decimal:
        """Return the pay rate of the first days of the ``ordinal``-th absence.

        Returns:
            ``1`` before :attr:`from_event`, the matching rate after.
        """
        if ordinal < self.from_event:
            return _ONE
        return self.rates[min(ordinal - self.from_event, len(self.rates) - 1)]


class CarenzaByEvent(BaseModel):
    """Carenza paid at a lower rate from the n-th sickness event of a year.

    Commercio Art. 187: the carenza is integrated at 100% for the first two
    events of the calendar year, 66% for the third, 50% for the fourth and
    not from the fifth.  A relapse continues its event; an event the CCNL
    exempts (``SicknessEpisode.short_absence_exempt``) is not counted.

    Attributes:
        from_event: First event of the calendar year paid less.
        rates: Carenza rate of the ``from_event``-th event, then of each
            later one; the last rate applies to every event after it.
        day_rates: Optional rates of waiting days for events after those in
            ``rates``; the last event rate otherwise applies to every day.
        short_term_months: Planned length in months up to which a fixed-term
            contract goes from the full rate straight to ``day_rates`` (Terme
            art. 44 point 4 c. III: "durata pari o inferiore a quattro mesi");
            ``None`` when the CCNL does not set those contracts apart.
        exemptions: Whether the CCNL exempts some events from the count
            (Commercio Art. 187 c. 3); ``False`` counts every event of the
            year (Commercio Art. 54 a: the apprentice carenza "limitatamente
            a sei eventi morbosi in ragione d'anno").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    from_event: int = Field(ge=2)
    rates: tuple[Decimal, ...] = Field(min_length=1)
    day_rates: tuple[Decimal, ...] | None = Field(default=None, min_length=1)
    short_term_months: int | None = Field(default=None, ge=1)
    exemptions: bool = True

    @model_validator(mode="after")
    def _short_term_rates(self) -> Self:
        """Require the rates a short contract goes to.

        Returns:
            The rule.

        Raises:
            ValueError: Without ``day_rates``.
        """
        if self.short_term_months is not None and self.day_rates is None:
            msg = "short_term_months needs day_rates"
            raise ValueError(msg)
        return self

    def for_contract(self, *, fixed_term: bool, months: int | None) -> Self:
        """Return the rule of a contract planned for ``months`` months.

        Returns:
            The rule with ``day_rates`` as the only ones for a fixed-term
            contract within ``short_term_months``; else the rule itself.
        """
        limit = self.short_term_months
        if not fixed_term or limit is None or months is None or months > limit:
            return self
        return self.model_copy(update={"rates": ()})

    def rate_of(self, ordinal: int, waiting_day: int = 1) -> Decimal:
        """Return the rate of a waiting day in the ``ordinal``-th event.

        Returns:
            ``1`` before :attr:`from_event`, the matching event rate after;
            after the listed events, the matching waiting-day rate if given.
        """
        if ordinal < self.from_event:
            return _ONE
        event_index = ordinal - self.from_event
        if event_index >= len(self.rates) and self.day_rates is not None:
            return self.day_rates[min(waiting_day - 1, len(self.day_rates) - 1)]
        return self.rates[min(event_index, len(self.rates) - 1)]


class HospitalStayRule(BaseModel):
    """Hospital stays paid in full within a reduced treatment.

    Federmeccanica Sez. Quarta Titolo VI art. 2: "I periodi di ricovero
    ospedaliero di durata superiore a 10 giorni continuativi sono retribuiti
    con l'intera retribuzione globale in aggiunta al trattamento economico
    di cui sopra fino ad un massimo di 61 giorni di calendario".

    Attributes:
        more_than_days: A stay counts when it lasts more than these
            consecutive days.
        max_full_days: Days of such stays paid in full at most, counted in
            the episode.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    more_than_days: int = Field(ge=0)
    max_full_days: int = Field(ge=1)


class SeriousIllnessRule(BaseModel):
    """Treatment of a particularly serious illness.

    Logistica Confetra art. 63: the "malattie particolarmente gravi, di cui
    alla circolare Inps 7.6.2016 n.95" are left out of the comporto count
    (c. 8) and paid "con la corresponsione dell'intera retribuzione globale
    mensile per 18 mesi" (c. 12).

    Concia art. 60 B instead extends the comporto of the "malattie
    invalidanti" (:attr:`SicknessSeniorityBand.serious_comporto_days`).

    Attributes:
        full_pay_days: Days of the episode paid in full; ``None`` when the
            CCNL pays it as any other.
        full_pay_months: ``full_pay_days`` in calendar months from the first
            day of the episode (Logistica: 18 months, not 540 days).
        outside_comporto: Whether the episode is left out of the comporto.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    full_pay_days: int | None = Field(default=None, ge=1)
    full_pay_months: int | None = Field(default=None, ge=1)
    outside_comporto: bool = False

    @model_validator(mode="after")
    def _months_of_days(self) -> Self:
        if self.full_pay_months and self.full_pay_days is None:
            msg = "full_pay_months restates full_pay_days in calendar months"
            raise ValueError(msg)
        return self

    def in_full_on(self, started_on: date, day: date) -> bool:
        """Return whether ``day`` is of the days paid in full.

        Returns:
            ``True`` up to the end of the months, or of the days, from the
            first day of the episode; ``False`` for an illness paid as others.
        """
        if self.full_pay_months is not None:
            return day < day_after_months(started_on, self.full_pay_months)
        return (day - started_on).days < (self.full_pay_days or 0)
