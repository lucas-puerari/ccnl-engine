"""A diaria that is a share of the daily pay, and the quotas of a mission."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

__all__ = ["DayTripAmounts", "MissionDayRate", "MissionQuotas", "TravelDailyShare"]


class MissionQuotas(BaseModel):
    """The whole quotas of the diaria the hours of a mission count.

    Energia art. 42: "liquidata in quote giornaliere indivisibili [...] da 0
    a 12 ore: nessuna quota; da oltre 12 ore fino a 36 ore: una quota; da
    oltre 36 fino a 60 ore: due quote, ecc. Quando la durata della trasferta
    superi le 15 ore senza che vi sia pernottamento, verrà liquidata una
    quota e mezza".

    Attributes:
        from_hours: Mission hours up to which no quota is due (12).
        quota_hours: Hours each further quota spans (24).
        long_day_hours: Hours a mission of one quota without an overnight
            stay must exceed for :attr:`long_day_quotas` (15); ``None`` for
            no such rule.
        long_day_quotas: The quotas of such a mission (1.5).
        nights_floor: Whether the quotas are at least the nights of the
            mission, ``mission_days`` less one with an overnight stay ("non
            inferiore al numero dei pernottamenti").
        rest_day_quota: Whether a mission on part of a non-working day
            (``TravelAllowanceEvent.rest_day_part``) adds one quota.

    The event states one mission (``days`` 1), its hours and these facts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    from_hours: Decimal = Field(ge=Decimal(0))
    quota_hours: Decimal = Field(default=Decimal(24), gt=Decimal(0))
    long_day_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    long_day_quotas: Decimal = Field(default=Decimal(1), gt=Decimal(0))
    nights_floor: bool = False
    rest_day_quota: bool = False


class MissionDayRate(BaseModel):
    """The share of the daily pay from a day of the mission on.

    Tessile moda artigianato art. 85, vetro impiegati: 40% "fino a 6
    giorni", then "al 25% della retribuzione per i periodi di missione da 7
    a 30 giorni" and "al 20% [...] dall'inizio del secondo mese".

    Attributes:
        from_day: Day of the mission, counted from 1, the share starts on.
        rate: Share of the daily pay of that day and the following ones.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    from_day: int = Field(ge=2)
    rate: Decimal = Field(gt=Decimal(0), le=Decimal(5))


class DayTripAmounts(BaseModel):
    """The amounts of a level for a mission without an overnight stay.

    Unionchimica art. 37 (chimica-concia): "Qualora, nei casi identificati
    dalle aliquote di cui sopra (50%, 35%, 20%) la missione non comporti il
    pernottamento fuori sede, le indennità giornaliere sono così
    determinate", a table by level and case.

    Attributes:
        whole: The amount of the case of the whole rate (50%).
        after_month: The amount past the first month of the mission (35%).
        reduced: The amount past its second month or for habitual travel
            (20%).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole: Decimal = Field(gt=Decimal(0))
    after_month: Decimal = Field(gt=Decimal(0))
    reduced: Decimal = Field(gt=Decimal(0))


class TravelDailyShare(BaseModel):
    """A diaria that is a share of the worker's daily pay.

    Commercio art. 172: "una diaria non inferiore al doppio della quota
    giornaliera della retribuzione di fatto [...]; qualora non vi sia
    pernottamento fuori sede la diaria verrà ridotta di un terzo".  Lavoro
    domestico art. 33 c. 2: "una diaria giornaliera, pari al 20% della
    retribuzione minima tabellare giornaliera [...] salvo il caso in cui il
    relativo obbligo fosse stato contrattualmente previsto nella lettera di
    assunzione".

    Attributes:
        rate: Share of the daily pay (2 for the double, 0.20 for 20%).
        base: ``"minimum"`` for the minimo of the level, ``"pay"`` for the
            retribuzione di fatto (minimo, seniority and cash allowances),
            ``"normal"`` for the minimo and seniority (Vigilanza art. 100:
            "quota giornaliera della normale retribuzione mensile"),
            ``"hourly"`` for the hour of the premiums of the CCNL, on its own
            divisor (Edilizia ANCE art. 21: the elements of art. 24 n. 3).
        divisor: Divisor of the monthly pay that gives the daily one.
        discount_before_rounding: Apply the mission discount to the raw share,
            not the rounded daily allowance (Unimatica art. 47).
        no_overnight_discount: Share the diaria drops by on a day without
            an overnight stay away (Commercio: a third; Farmacie municipalizzate
            art. 26: all, the diaria is "per ogni pernottamento").
        hiring_letter_exempts: Whether no diaria is due when the hiring
            letter provides for the duty to travel (Lavoro domestico).
        abroad_rate: Share of a trasferta abroad, when the CCNL sets its own
            (Agenzie di viaggio art. 184 c. 6: 20%); ``None`` for ``rate``.
        partial_from_hours: Hours away a day of less than 24 must exceed to
            be paid at ``partial_rate``; fewer pay nothing (Agenzie di viaggio
            art. 184 c. 2 d: 10% "per le assenze inferiori alle ventiquattro
            ore, ma superiori alle sei ore"); 24 pays no day under 24 hours
            (Occhiali art. 96: not due "nel caso che l'assenza dalla sede per
            missione non superi le 24 ore").  ``None`` pays every day whole.
        partial_rate: Share of such a day.
        abroad_rate_overrides: Use the foreign share instead of the partial
            or habitual share abroad, retaining the minimum duration.
        last_fraction_from: Hours away from which, inclusive, the last
            fraction of a mission longer than 24 hours is a day of trasferta
            (Chimica art. 25: "la frazione ultima di tempo superiore o pari a
            12 ore"), where a single day must exceed ``partial_from_hours``;
            ``None`` applies the same threshold to both.
        excluded: Codes of the allowances the monthly pay of ``base`` leaves
            out (Logistica art. 79: the EDR of 2021, without effect on any
            institute); empty for none.
        included: Codes of the allowances the minimo of the CCNL's table
            comprises beside the base (Lavoro domestico art. 34 c. 2 a: the
            minimo of the levels D and D super is "comprensiva [...] di [...]
            indennità di funzione"); only with ``base`` ``"minimum"``.
        mission_quotas: The quotas the hours of the whole mission count, the
            diaria being one quota (Energia art. 42); ``None`` pays each day.
        habitual_rate: Share of every day paid of a worker whose job is
            habitual travel, in place of the other rates (Industria
            turistica art. 196: "in ogni caso pari al dieci per cento");
            ``None`` without one (``habitual_discount`` may lower it).
        day_trip_hour_rate: Share of the hourly pay (``monthly`` over
            :attr:`day_trip_hour_divisor`) for each hour worked on a
            trasferta that ends within the day, without an overnight stay,
            in place of the diaria (Legno-lapidei artigianato art. 48 A 4:
            "una indennità del 15% per le ore di lavoro effettivamente
            prestate"); ``None`` pays such a day as any other.
        day_trip_hour_divisor: Hourly divisor of that share (174).
        second_day_hour_rate: Extra hourly share for work on the second and
            final day of a two-day overnight mission; unset pays none.
        day_rates: The shares of the later days of a mission, by the day
            they start on, in place of :attr:`rate` (vetro impiegati: 25%
            from day 7, 20% from day 31); the event states the day of the
            mission it starts on.  Empty for one share of every day.
        day_trip_levels: The amounts of a mission without an overnight
            stay by level code, in place of the share (Unionchimica art.
            37); empty for none.
        overnight_pays_none: Whether a day with an overnight stay away pays
            no diaria, the costs refunded instead (Edilizia artigianato art.
            24 A: "In caso di pernottamento in luogo, l'operaio non ha diritto
            alla diaria"); needs :attr:`day_trip_hour_rate` for the days
            without one.
        no_overnight_deduction: Amount the monthly pay of ``base`` drops by
            on a day without an overnight stay away (Chimica art. 25: "dovrà
            essere considerata al netto della cifra di 232,41 euro");
            ``None`` without one.
        mission_from_hours: Hours the whole mission must exceed for any
            diaria, every day of it then paid (Legno-lapidei artigianato art.
            48 bis: "qualora questa superi le 24 ore [...] per tutto il
            periodo di durata della trasferta"); ``None`` pays every mission.
        mission_from_hours_by_rota: Contractual daily hours that replace the
            default threshold for the specified rota (Federdat arts. 80-87).
        assume_mission_long_enough: Keep the allowance when the mission hours
            are unstated, with a non-blocking notice.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(5))
    base: Literal["minimum", "pay", "normal", "hourly"]
    divisor: Decimal = Field(default=Decimal(26), gt=Decimal(0))
    discount_before_rounding: bool = False
    no_overnight_discount: Decimal = Field(
        default=Decimal(0), ge=Decimal(0), le=Decimal(1)
    )
    hiring_letter_exempts: bool = False
    abroad_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    abroad_rate_overrides: bool = False
    partial_from_hours: Decimal | None = Field(
        default=None, ge=Decimal(0), le=Decimal(24)
    )
    partial_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    last_fraction_from: Decimal | None = Field(
        default=None, gt=Decimal(0), lt=Decimal(24)
    )
    excluded: tuple[str, ...] = ()
    included: tuple[str, ...] = ()
    mission_quotas: MissionQuotas | None = None
    habitual_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    day_trip_hour_rate: Decimal | None = Field(
        default=None, gt=Decimal(0), le=Decimal(1)
    )
    day_trip_hour_divisor: Decimal | None = Field(default=None, gt=Decimal(0))
    second_day_hour_rate: Decimal | None = Field(
        default=None, gt=Decimal(0), le=Decimal(1)
    )
    overnight_pays_none: bool = False
    mission_from_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    mission_from_hours_by_rota: dict[str, Decimal] = Field(default_factory=dict)
    assume_mission_long_enough: bool = False
    no_overnight_deduction: Decimal | None = Field(default=None, gt=Decimal(0))
    day_trip_levels: dict[str, DayTripAmounts] = Field(default_factory=dict)
    day_rates: tuple[MissionDayRate, ...] = ()

    @model_validator(mode="after")
    def _partial_pair(self) -> Self:
        if (self.partial_from_hours is None) != (self.partial_rate is None):
            msg = "a partial day of the diaria needs its hours and its rate"
            raise ValueError(msg)
        if self.included and self.base != "minimum":
            msg = "only a share of the minimo names the allowances it includes"
            raise ValueError(msg)
        if (self.day_trip_hour_rate is None) != (self.day_trip_hour_divisor is None):
            msg = "the hourly share of a day trip needs its rate and its divisor"
            raise ValueError(msg)
        if self.second_day_hour_rate is not None and self.day_trip_hour_divisor is None:
            msg = "the second-day hourly share needs an hourly divisor"
            raise ValueError(msg)
        if self.base == "hourly" and {self.divisor, self.day_trip_hour_divisor} != {1}:
            msg = "a share of the hour of the premiums has no divisor of its own"
            raise ValueError(msg)
        if self.overnight_pays_none and self.day_trip_hour_rate is None:
            msg = "a diaria of the day trips only needs their hourly share"
            raise ValueError(msg)
        days = [r.from_day for r in self.day_rates]
        if days != sorted(set(days)):
            msg = "the day rates of a mission must start on growing days"
            raise ValueError(msg)
        return self
