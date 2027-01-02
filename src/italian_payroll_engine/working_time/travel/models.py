"""The CCNL daily travel allowance (indennità di trasferta) and its bands."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from italian_payroll_engine.working_time.travel.agreed.models import AgreedDiaria
from italian_payroll_engine.working_time.travel.band.models import (
    FrozenPayRises,
    TravelAllowanceBand,
)
from italian_payroll_engine.working_time.travel.hours.models import (
    TravelHourlyService,
    TravelHoursTiers,
)
from italian_payroll_engine.working_time.travel.mission.models import MissionDiaria
from italian_payroll_engine.working_time.travel.quota.models import (
    FuelMileageRule,
    TravelQuotas,
)
from italian_payroll_engine.working_time.travel.receipts.models import (
    MissionExpenses,
    MonthlyMissionReceipts,
)
from italian_payroll_engine.working_time.travel.relocation.models import (
    RelocationDays,
    RelocationMonths,
    RelocationSettlement,
    RelocationShare,
)
from italian_payroll_engine.working_time.travel.replaced.models import TravelReplacement
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

__all__ = [
    "CcnlTravelAllowance",
    "TravelMealDay",
]


class TravelMealDay(BaseModel):
    """CCNL amounts of a trasferta day by the meal taken away.

    Consorzi di bonifica Allegato B art. 5: "Euro 1,50 per servizi prestati
    in trasferta entro l'arco della mezza giornata [...]; Euro 2,00 per
    servizi prestati in trasferta per tutta la giornata", the whole day
    when the worker must "consumare il pasto in trasferta con prosecuzione
    della sua attività".  A day with an overnight stay is a missione, whose
    refunds are not pay: none.

    Attributes:
        half_day: Amount of a day without a meal away.
        whole_day: Amount of a day with a meal away.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    half_day: TimeSeries
    whole_day: TimeSeries


class ReducedDiaria(BaseModel):
    """Current-pay bands for an eligible on-shift absence, by continuity."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    continuous: tuple[TravelAllowanceBand, ...]
    non_continuous: tuple[TravelAllowanceBand, ...]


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
        mission_day_hours: Hours of a whole day of mission, where the bands of
            ``mission_duration`` pay the mission and not each of its days: a
            longer mission is paid its last band for every such day, and the
            same rate for each hour left, rounded (Forze di polizia, D.P.R.
            57/2022 art. 9: 24); ``None`` pays the band for each day.
        bands_by_distance: Whether the bands are read on the kilometres of
            the trip (``TravelAllowanceEvent.distance_km``, Contoterzismo art.
            25) instead of on hours.
        bands_divisor: The divisor of the monthly pay whose share the bands
            state, in place of amounts (Fiori recisi art. 39: a percentage of
            the retribuzione globale over 26); ``None`` for bands in EUR.
        bands_excluded: Codes of the allowances that monthly pay leaves out
            (Autoferrotranvieri: the EDR 2024 'non rientra nella retribuzione
            normale', intesa 11 dicembre 2024); empty for none.
        bands_frozen: The rises since a freeze of the diaria, left out of
            that monthly pay too; ``None`` without a freeze.
        bands_full_time: Clause retaining the full-time base for part-timers;
            ``None`` keeps the worker's actual monthly pay.
        reduced_diaria: Alternate duration bands on current monthly pay, only
            for travel expressly declared eligible; the overnight share still
            uses the ordinary (possibly frozen) travel base.
        overnight_share: Share of that daily pay added to a band paid on a
            day with an overnight stay away (Autoferrotranvieri art. 20 c. 4
            and 11: the pernottazione, 40%); ``None`` without one.
        dormitory_overnight_share: Overnight share instead when the event
            states a company dormitory; ``None`` keeps the ordinary share.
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
        night_on_overlap: Whether it is due too for a day with a trasferta
            allowance whose absence overlaps the night hours (Logistica art.
            16: "anche in parte, con l'orario notturno").
        overnight: Amount of a day with an overnight stay away, which absorbs
            the bands (Autostrade art. 80 c. 1 lett. c: 30 euro); ``None``.
        max_days_per_month: Trasferta days of a month the allowance pays,
            the later ones paid none (Comunicazione artigianato art. 53: "per
            un massimo di 10 giornate lavorative al mese"); ``None``.
        sickness_days: Days of an illness or an injury away the allowance
            still pays (Federmeccanica art. 7: "per un periodo massimo di
            giorni 10"); ``None`` for no such clause.
        expense_share: Share of the documented board and lodging of a day
            with an overnight stay, in place of bands (Tabacco art. 36: "più
            il 20% delle spese documentate"); ``None`` without one.
        day_expense_share: Share of the documented meals of a whole day away
            without an overnight stay (Edilizia artigianato art. 58: "una
            indennità del 15% sull'ammontare delle spese di vitto"); ``None``
            pays such a day none.
        travel_hours_share: Share of the hourly pay for each hour of travel
            outside the working hours (Laterizi art. 89 lett. a: 35%), on top
            of the daily amount; ``None`` without one.  Alone, without a
            daily amount (Assaeroporti G31 c. 4: 10%), the day pays only it.
        travel_hours_amount: Amount of each of those hours, in place of a share
            of the pay: an increase of the allowance of the day, due only with
            it (Forze di polizia, D.P.R. 51/2009 art. 13 c. 7: 8.00 euro).
        travel_hours_base: The elements of that hourly pay (Assaeroporti G31
            c. 4: minimo and contingenza); ``None`` for the CCNL hourly base.
        travel_hours_base_excluded: Allowances omitted from the travel quota;
            ``None`` inherits the ordinary exclusions, empty includes them all.
        travel_hours_daily_cap: Maximum paid travel hours per day; ``None``
            pays all the stated hours.
        travel_hours_absorbed: Whether a paid daily amount absorbs the hours
            of travel (Unionchimica art. 37: "assorbe [...] il tempo di viaggio").
        hourly_services: Amounts of an hour away by the kind of service
            (``TravelAllowanceEvent.hourly_service``), in place of the daily
            one for the events that state it.
        meal_day: Amounts of a day by the meal taken away, in place of bands
            (:class:`TravelMealDay`); ``None`` without them.
        quotas: Amounts by meals and lodging in place of the bands of hours
            (Federmeccanica); ``bands`` is then empty.
        daily_share: A share of the daily pay in place of bands and quotas
            (:class:`TravelDailyShare`); ``None`` without one.
        categories: The worker categories the allowance is for, the others
            paid none (Occhiali art. 96: impiegati).  Empty for every category.
        roles: The role codes (``Employment.roles``) the allowance is for;
            the others are refunded their costs and paid none (Autorimesse
            art. 22: the "personale viaggiante").  Empty for every worker.
        absorbing_roles: The role codes whose own allowance absorbs the
            diaria: their holders are paid none (Edilizia Art. 21 B: the
            indennità di cantiere ferroviario, "sostitutiva ed assorbente
            della diaria").  Empty for none.
        legacy_section: The allowance of an employer of the legacy section
            (``EmployerProfile.legacy_section_applicable``) in place of this
            one (Logistica art. 79); ``None`` without one.
        by_category: The allowance of a worker category in place of this
            one (Ceramica art. 42: operai and impiegati apart).
        by_level: The allowance of a level in place of its category's amount
            (ABI annex 7: unified area and third area have distinct diarie).
        by_subsector: The allowance of an employer sub-sector
            (``EmployerProfile.subsector``) in place of this one
            (Autoferrotranvieri: the rail and navigation services, the ANAV
            companies); an employer stating none takes this one.
        by_role: The allowance of the holders of a role
            (``Employment.roles``) in place of this one (Commercio art. 185:
            the "addetti al trasporto delle merci a mezzo autocarri e
            autotreni", a share of the daily pay by the hours away); a worker
            whose roles are unknown or hold none of them takes this one.
        outside_municipality_only: Whether only a trasferta outside the
            comune of the place of work is paid the allowance (Quadri e
            impiegati agricoli art. 38); one within it is refunded its costs.
        mission_days_from: Calendar days the whole mission must span for the
            allowance (AGIDAE Scuola art. 36 c. 2, 2); a shorter one is paid
            none.  ``None`` for every mission.
        subsectors: The sub-sectors (``EmployerProfile.subsector``) the
            allowance is for; the employers of the others refund the costs
            and pay none (Industria turistica art. 196: the imprese di viaggi
            only).  Empty for every employer.
        others_agreed: Whether the sub-sectors outside :attr:`subsectors`,
            and an employer stating none, agree their diaria (Tessile moda
            artigianato art. 85): an event without ``daily_amount`` is paid
            none, with a non-blocking notice.
        agreed_diaria: The levels whose diaria is the individual agreement's
            and its shares (:class:`AgreedDiaria`); ``None`` for no such level.
        trip_agreement: The clause that lets the parties pay by the trip and
            keeps the flat trasferta whole; ``None`` without one.
        excluded_levels: Levels paid none (Logistica art. 6: the riders).
        relocation_child_share: Share of the diaria of a transfer paid for
            each dependent child moving with the worker (Commercio art. 186
            b) 4: "ridotta a tre quinti"); ``None`` when the CCNL pays the
            worker's diaria alone.
        relocation_dependant_share: Share for other eligible moving family
            members when a family diaria is provided; one unless stated.
        relocation_days: Days of diaria a transfer pays to some levels,
            whatever the event's ``days``; ``None`` for no such clause.
        relocation_share: The diaria of a transfer as a share of the pay.
        relocation_months: Months of pay of a transfer, in place of a diaria.
        relocation_settlement: The fixed amounts paid once for a transfer.
        replaced: The workers paid something else in its place.
        host_element: The hourly element of the provincial tables the pay of a
            trasferta is kept up to, less the diaria, in the province of the
            work (Edilizia ANCE art. 21 A: "indennità territoriale temporanea").
        documented_refunds: Clauses that repay approved actual expenses,
            by the caller's refund code, separately from any daily allowance.
        provenance: Source and status of the amounts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[TravelAllowanceBand, ...] = ()
    tfr_base: Literal["none", "whole", "above_exempt", "travel_hours"] | None = None
    mission_duration: bool = False
    mission_day_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    bands_divisor: Decimal | None = Field(default=None, gt=Decimal(0))
    bands_excluded: tuple[str, ...] = ()
    bands_frozen: FrozenPayRises | None = None
    bands_full_time: RuleProvenance | None = None
    reduced_diaria: ReducedDiaria | None = None
    overnight_share: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(5))
    dormitory_overnight_share: Decimal | None = Field(default=None, ge=0, le=5)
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
    night_on_overlap: bool = False
    overnight: TimeSeries | None = None
    expense_share: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    max_days_per_month: int | None = Field(default=None, ge=1)
    sickness_days: int | None = Field(default=None, ge=1)
    day_expense_share: Decimal | None = Field(default=None, gt=0, le=Decimal(1))
    travel_hours_share: Decimal | None = Field(default=None, gt=0, le=Decimal(2))
    travel_hours_amount: TimeSeries | None = None
    travel_hours_base: HourlyBaseMethod | None = None
    travel_hours_base_excluded: tuple[str, ...] | None = None
    travel_hours_daily_cap: Decimal | None = Field(default=None, gt=0, le=Decimal(24))
    travel_hours_tiers: TravelHoursTiers | None = None
    replaced: TravelReplacement | None = None
    travel_hours_absorbed: bool = False
    hourly_services: dict[str, TravelHourlyService] = Field(default_factory=dict)
    meal_day: TravelMealDay | None = None
    quotas: TravelQuotas | None = None
    mission_diaria: MissionDiaria | None = None
    monthly_mission_receipts: MonthlyMissionReceipts | None = None
    mission_expenses: MissionExpenses | None = None
    daily_share: TravelDailyShare | None = None
    categories: tuple[WorkerCategory, ...] = ()
    roles: tuple[str, ...] = ()
    absorbing_roles: tuple[str, ...] = ()
    legacy_section: CcnlTravelAllowance | None = None
    by_category: dict[WorkerCategory, CcnlTravelAllowance] = Field(default_factory=dict)
    by_level: dict[str, CcnlTravelAllowance] = Field(default_factory=dict)
    by_subsector: dict[str, CcnlTravelAllowance] = Field(default_factory=dict)
    by_role: dict[str, CcnlTravelAllowance] = Field(default_factory=dict)
    outside_municipality_only: bool = False
    mission_days_from: int | None = Field(default=None, ge=2)
    subsectors: tuple[str, ...] = ()
    others_agreed: bool = False
    agreed_diaria: AgreedDiaria | None = None
    trip_agreement: RuleProvenance | None = None
    excluded_levels: tuple[str, ...] = ()
    relocation_child_share: Decimal | None = Field(default=None, gt=0, le=Decimal(1))
    relocation_dependant_share: Decimal | None = Field(
        default=None, gt=0, le=Decimal(1)
    )
    relocation_days: RelocationDays | None = None
    relocation_share: RelocationShare | None = None
    relocation_months: RelocationMonths | None = None
    relocation_settlement: RelocationSettlement | None = None
    host_element: str | None = None
    documented_refunds: dict[str, RuleProvenance] = Field(default_factory=dict)
    fuel_mileage: FuelMileageRule | None = None
    provenance: RuleProvenance | None = None

    @property
    def _daily_kinds(self) -> int:
        """How many ways of paying the day of a trasferta are stated."""
        return sum((
            bool(self.bands),
            self.quotas is not None,
            self.daily_share is not None,
            self.expense_share is not None,
            self.meal_day is not None,
            self.mission_expenses is not None,
        ))

    @property
    def transfers_alone(self) -> bool:
        """Whether the CCNL pays the transfers and nothing for a trasferta."""
        return not self._daily_kinds and self.travel_hours_share is None

    @property
    def refunds_alone(self) -> bool:
        """Whether the CCNL repays documented expenses and sets no amount."""
        return self.transfers_alone and bool(self.documented_refunds)

    @model_validator(mode="after")
    def _bands_or_quotas(self) -> Self:
        """Allow documented reimbursements without a flat travel allowance.

        Returns:
            The validated travel rules.

        Raises:
            ValueError: If daily payment methods conflict or no rule is stated.
        """
        kinds = self._daily_kinds
        relocation = self.relocation_share or self.relocation_months
        if kinds > 1 or (
            self.transfers_alone and relocation is None and not self.documented_refunds
        ):
            msg = "bands, quotas, meal days, a daily or expense share: exactly one"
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
