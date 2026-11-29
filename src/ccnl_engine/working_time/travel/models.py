"""The CCNL daily travel allowance (indennità di trasferta) and its bands."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "CcnlTravelAllowance",
    "TravelAllowanceBand",
    "TravelDailyShare",
    "TravelQuotas",
]


class TravelAllowanceBand(BaseModel):
    """Daily travel allowance of the CCNL for a span of hours away.

    Attributes:
        hours_from: First hour of the span (at least this many hours).
        hours_until: Hours the span stays below; ``None`` for no limit.
        hours_from_exclusive: Whether the span starts above ``hours_from``
            (Studi art. 115: a mission "superiore alle 8 ore").
        hours_until_inclusive: Whether the span includes ``hours_until``.
        italy: Daily amount of a trasferta in Italy.
        abroad: Daily amount abroad; ``None`` when the CCNL sets none (Autostrade).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours_from: Decimal = Field(ge=Decimal(0))
    hours_until: Decimal | None = None
    hours_from_exclusive: bool = False
    hours_until_inclusive: bool = False
    italy: TimeSeries
    abroad: TimeSeries | None = None

    def holds(self, hours: Decimal) -> bool:
        """Return whether ``hours`` away fall in the span.

        Returns:
            Whether ``hours`` is past ``hours_from`` (or at it, unless
            exclusive) and below ``hours_until`` (or at it, if inclusive).
        """
        lower = (
            hours > self.hours_from
            if self.hours_from_exclusive
            else hours >= self.hours_from
        )
        upper = self.hours_until is None or (
            hours <= self.hours_until
            if self.hours_until_inclusive
            else hours < self.hours_until
        )
        return lower and upper


class TravelQuotas(BaseModel):
    """CCNL amounts of a trasferta by its meals and lodging.

    Federmeccanica art. 7 (Sez. Quarta, Titolo I): "Trasferta intera" for
    two meals and the overnight stay, otherwise a "Quota per il pasto
    meridiano o serale" for each meal and a "Quota per il pernottamento",
    each due on its own conditions (distance, return times).

    Attributes:
        whole: Amount of a day with both meals and the overnight stay;
            ``None`` when the CCNL sets none, and the day is its quotas.
        meal: Amount of each meal.
        overnight: Amount of the overnight stay.
        abroad_meal: Amount of each meal abroad; ``None`` when the CCNL
            sets none, and a trasferta abroad is not priced.
        abroad_overnight: Amount of the overnight stay abroad, with
            ``abroad_meal``.
        above_hours: Hours of service away a day must exceed for any quota
            (Autorimesse art. 22: none when the service "non superi nel
            complesso le 6 ore continuative"); ``None`` for no threshold.
        in_kind_bands: Spans of hours away paid in place of the quotas when
            board and lodging are agreed in kind (Autorimesse art. 22: the
            treatment "convenzionato alla pari con il trattamento di vitto e
            alloggio dei viaggiatori"); empty without them.
        provenance: Source of the amounts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    whole: TimeSeries | None = None
    meal: TimeSeries
    overnight: TimeSeries
    abroad_meal: TimeSeries | None = None
    abroad_overnight: TimeSeries | None = None
    above_hours: Decimal | None = Field(default=None, ge=Decimal(0))
    in_kind_bands: tuple[TravelAllowanceBand, ...] = ()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _abroad_pair(self) -> Self:
        if (self.abroad_meal is None) != (self.abroad_overnight is None):
            msg = "the quotas abroad need both the meal and the overnight stay"
            raise ValueError(msg)
        return self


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
            "quota giornaliera della normale retribuzione mensile").
        divisor: Divisor of the monthly pay that gives the daily one.
        no_overnight_discount: Share the diaria drops by on a day without
            an overnight stay away (Commercio: a third).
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
        excluded: Codes of the allowances the monthly pay of ``base`` leaves
            out (Logistica art. 79: the EDR of 2021, without effect on any
            institute); empty for none.
        habitual_rate: Share of every day paid of a worker whose job is
            habitual travel, in place of the other rates (Industria
            turistica art. 196: "in ogni caso pari al dieci per cento");
            ``None`` without one (``habitual_discount`` may lower it).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=Decimal(0), le=Decimal(5))
    base: Literal["minimum", "pay", "normal"]
    divisor: Decimal = Field(default=Decimal(26), gt=Decimal(0))
    no_overnight_discount: Decimal = Field(
        default=Decimal(0), ge=Decimal(0), lt=Decimal(1)
    )
    hiring_letter_exempts: bool = False
    abroad_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    partial_from_hours: Decimal | None = Field(
        default=None, ge=Decimal(0), le=Decimal(24)
    )
    partial_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    excluded: tuple[str, ...] = ()
    habitual_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))

    @model_validator(mode="after")
    def _partial_pair(self) -> Self:
        if (self.partial_from_hours is None) != (self.partial_rate is None):
            msg = "a partial day of the diaria needs its hours and its rate"
            raise ValueError(msg)
        return self


class CcnlTravelAllowance(BaseModel):
    """CCNL amounts of the daily travel allowance (indennità di trasferta).

    Attributes:
        bands: Spans of hours away with their amounts; fewer hours than the
            first span give no allowance.
        tfr_base: What of the allowance enters the TFR base: ``"none"``,
            ``"whole"``, or ``"above_exempt"`` (the part above the IRPEF
            exemption, Logistica art. 62 c. 7); ``None`` when the CCNL states
            none (Studi art. 115), and the event must state it.
        mission_duration: Whether the bands are read on the hours of the
            whole mission (``TravelAllowanceEvent.mission_hours``) instead of
            the hours away of a day.
        bands_by_distance: Whether the bands are read on the kilometres of
            the trip (``TravelAllowanceEvent.distance_km``, Contoterzismo art.
            25) instead of on hours.
        bands_divisor: The divisor of the monthly pay whose share the bands
            state, in place of amounts (Fiori recisi art. 39: a percentage of
            the retribuzione globale over 26); ``None`` for bands in EUR.
        habitual_discount: Share the diaria drops by for travel habitual to
            the job; ``long_mission_discount`` for a mission over a calendar
            month, ``two_month_mission_discount`` past its second month
            (Unimatica art. 47: 50% falls to 35%, then 20%).  Together they
            lower it once, by the largest (Studi art. 115: 10%).
        night_allowance: Amount for each day of at least
            :attr:`night_from_hours` away (Logistica art. 16: 0.93 per
            trasferta of 18 to 24 hours), pay of the period that enters the
            TFR base; ``None`` without one.
        night_from_hours: Hours away from which the night allowance is due.
        overnight: Amount of a day with an overnight stay away, which absorbs
            the bands (Autostrade art. 80 c. 1 lett. c: 30 euro); ``None``.
        quotas: Amounts by meals and lodging in place of the bands of hours
            (Federmeccanica); ``bands`` is then empty.
        daily_share: A share of the daily pay in place of bands and quotas
            (:class:`TravelDailyShare`); ``None`` without one.
        categories: The worker categories the allowance is for; the others
            are refunded their costs and paid none (Occhiali art. 96: the
            impiegati only).  Empty for every category.
        roles: The role codes (``Employment.roles``) the allowance is for;
            the others are refunded their costs and paid none (Autorimesse
            art. 22: the "personale viaggiante").  Empty for every worker.
        legacy_section: The allowance of an employer of the legacy section
            (``EmployerProfile.legacy_section_applicable``) in place of this
            one (Logistica art. 79); ``None`` without one.
        by_category: The allowance of a worker category in place of this
            one (Ceramica art. 42: operai and impiegati apart).
        outside_municipality_only: Whether only a trasferta outside the
            comune of the place of work is paid the allowance (Quadri e
            impiegati agricoli art. 38: "in caso di trasferta al di fuori
            dal territorio comunale sede di lavoro"); one within it is
            refunded its costs and paid none.
        mission_days_from: Calendar days the whole mission must span for the
            allowance (AGIDAE Scuola art. 36 c. 2: the staff "impegnato per
            più giorni", 2); a shorter one is paid none.  ``None`` for every
            mission.
        subsectors: The sub-sectors (``EmployerProfile.subsector``) the
            allowance is for; the employers of the others refund the costs
            and pay none (Industria turistica art. 196: the imprese di viaggi
            only).  Empty for every employer.
        provenance: Source and status of the amounts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[TravelAllowanceBand, ...] = ()
    tfr_base: Literal["none", "whole", "above_exempt"] | None = None
    mission_duration: bool = False
    bands_divisor: Decimal | None = Field(default=None, gt=Decimal(0))
    bands_by_distance: bool = False
    habitual_discount: Decimal = Field(default=Decimal(0), ge=Decimal(0), le=Decimal(1))
    long_mission_discount: Decimal = Field(
        default=Decimal(0), ge=Decimal(0), le=Decimal(1)
    )
    two_month_mission_discount: Decimal = Field(
        default=Decimal(0), ge=Decimal(0), le=Decimal(1)
    )
    night_allowance: TimeSeries | None = None
    night_from_hours: Decimal = Decimal(18)
    overnight: TimeSeries | None = None
    quotas: TravelQuotas | None = None
    daily_share: TravelDailyShare | None = None
    categories: tuple[WorkerCategory, ...] = ()
    roles: tuple[str, ...] = ()
    legacy_section: CcnlTravelAllowance | None = None
    by_category: dict[WorkerCategory, CcnlTravelAllowance] = Field(default_factory=dict)
    outside_municipality_only: bool = False
    mission_days_from: int | None = Field(default=None, ge=2)
    subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _bands_or_quotas(self) -> Self:
        kinds = (
            bool(self.bands),
            self.quotas is not None,
            self.daily_share is not None,
        )
        if sum(kinds) != 1:
            msg = "a travel allowance has bands, quotas or a daily share, exactly one"
            raise ValueError(msg)
        return self

    def band_of(self, hours: Decimal) -> TravelAllowanceBand | None:
        """Return the span of ``hours`` away.

        Returns:
            The band holding ``hours``, ``None`` below the first.
        """
        return next((b for b in self.bands if b.holds(hours)), None)

    @property
    def any_hours(self) -> bool:
        """Whether a single band pays every day whatever the hours away.

        Returns:
            ``True`` for one daily band from zero hours with no limit, read
            on the hours of the day: the event need not state them.
        """
        if self.mission_duration or len(self.bands) != 1:
            return False
        band = self.bands[0]
        return (
            band.hours_from == 0
            and not band.hours_from_exclusive
            and band.hours_until is None
        )
