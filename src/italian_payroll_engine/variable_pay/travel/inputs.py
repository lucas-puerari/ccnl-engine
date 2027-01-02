"""The trasferta event of a payroll run: a block of days away and its facts."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.territorial.province.validators import check_province_code
from italian_payroll_engine.validators import (
    require_bool,
    require_choice,
    require_code,
    require_date,
    require_decimal,
    require_int,
)
from italian_payroll_engine.working_time.travel.quota.models import FuelMileage

if TYPE_CHECKING:
    from datetime import date

__all__ = ["DocumentedRefund", "TravelAllowanceEvent"]

_ZERO = Decimal(0)
_TRAVEL_SPANS = (
    ("hours_away", Decimal(24)),
    ("mission_hours", None),
    ("distance_km", None),
    ("documented_expenses", None),
    ("eligible_meal_expenses", None),
    ("travel_hours", Decimal(24)),
    ("travel_hours_at_work", Decimal(24)),
    ("worked_hours", Decimal(24)),
)
_TRAVEL_FLAGS = (
    "outside_municipality",
    "abroad",
    "trasfertista",
    "habitual_travel",
    "company_dormitory",
    "relocation",
    "not_travelled",
    "harsh_site",
    "special_mission",
    "breakfast",
)
_MEALS_LODGING = ("none", "one", "both")
_TFR_BASES = ("none", "whole", "above_exempt")


def _check_trips(event: TravelAllowanceEvent) -> None:
    """Reject an agreed pay of the trips without the trasferta it holds.

    Raises:
        InvalidInputError: When ``daily_amount`` is missing.
    """
    if event.trip_pay is not None and event.daily_amount is None:
        msg = "the agreed pay of the trips needs the flat trasferta it holds"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent.daily_amount", feature="travel_allowance"
        )


def _check_mileage(event: TravelAllowanceEvent) -> None:
    """Validate the approved refund without treating it as a daily allowance.

    Raises:
        InvalidInputError: With an invalid amount or two competing payments.
    """
    name = "TravelAllowanceEvent"
    require_decimal(
        event.mileage_reimbursement,
        f"{name}.mileage_reimbursement",
        feature="travel_allowance",
        positive=True,
        optional=True,
    )
    if event.mileage_reimbursement is not None and event.daily_amount is not None:
        msg = "state the mileage refund separately from a daily allowance"
        raise InvalidInputError(
            msg, field=f"{name}.daily_amount", feature="travel_allowance"
        )


def _check_fuel_mileage(event: TravelAllowanceEvent) -> None:
    """Check that an authorised fuel refund has its own travel event.

    Raises:
        InvalidInputError: When the input is invalid, grouped or double counted.
    """
    if event.fuel_mileage is None:
        return
    if (
        not isinstance(event.fuel_mileage, FuelMileage)
        or event.days != 1
        or any((
            event.daily_amount is not None,
            event.documented_refund is not None,
            event.mileage_reimbursement is not None,
            event.relocation,
            event.not_travelled,
            event.special_mission,
            event.eligible_meal_expenses is not None,
            event.breakfast,
            event.meals,
            event.overnight,
        ))
    ):
        msg = "state an approved fuel mileage refund alone for one journey"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent.fuel_mileage", feature="travel_allowance"
        )
    require_decimal(
        event.distance_km,
        "TravelAllowanceEvent.distance_km",
        positive=True,
        feature="travel_allowance",
    )


@dataclass(frozen=True, slots=True)
class DocumentedRefund:
    """An approved actual expense, separate from a flat allowance.

    Attributes:
        code: The refund clause the employer checked and approved.
        amount: Total documented cost approved for repayment.
        exempt_amount: Part the caller establishes is exempt, after checking
            the tax and documentation conditions of the actual expense.
    """

    code: str
    amount: Decimal
    exempt_amount: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        feature = "travel_allowance"
        require_code(self.code, "DocumentedRefund.code", feature=feature)
        require_decimal(
            self.amount, "DocumentedRefund.amount", positive=True, feature=feature
        )
        require_decimal(
            self.exempt_amount,
            "DocumentedRefund.exempt_amount",
            minimum=_ZERO,
            maximum=self.amount,
            feature=feature,
        )


def _check_documented_refund(event: TravelAllowanceEvent) -> None:
    """Validate the documented expense on an otherwise separate event.

    Raises:
        InvalidInputError: When the input is not a documented refund or when
            the event combines it with another travel payment.
    """
    refund = event.documented_refund
    if refund is None:
        return
    if not isinstance(refund, DocumentedRefund) or any((
        event.daily_amount is not None,
        event.mileage_reimbursement is not None,
        event.relocation,
        event.not_travelled,
    )):
        msg = "state a DocumentedRefund separately from other travel payments"
        raise InvalidInputError(
            msg,
            field="TravelAllowanceEvent.documented_refund",
            feature="travel_allowance",
        )


def _check_mission_payment(event: TravelAllowanceEvent) -> None:
    """Reject incompatible payment modes for the same mission event.

    Raises:
        InvalidInputError: When the caller states competing payment modes.
    """
    modes = (
        event.special_mission,
        event.eligible_meal_expenses is not None,
        event.daily_amount is not None
        or event.mileage_reimbursement is not None
        or event.documented_refund is not None,
    )
    if sum(modes) > 1:
        msg = "state a special mission, meal receipts or a separate payment, not both"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent", feature="travel_allowance"
        )


@dataclass(frozen=True)
class TravelAllowanceEvent:
    """Daily travel allowance (indennità di trasferta) of a block of days.

    The allowance outside the comune is income only above the daily cap of
    art. 51 c. 5 TUIR, for IRPEF and INPS alike (art. 12 c. 2 L. 153/1969);
    within the comune it is income in full.  One event covers days with the
    same daily amount and the same conditions. ``mileage_reimbursement`` is
    instead the employer-confirmed total refund for a documented vehicle trip,
    without a daily allowance. It is exempt from tax and contributions, within
    the municipality too: from 2025 art. 51 c. 5 TUIR leaves out of the income
    the travel and transport costs "comprovate e documentate" (D.Lgs. 192/2024;
    Agenzia delle Entrate, circolare 15/E of 22 December 2025). A refund above
    the ACI cost of the kilometres is pay, which the caller states apart. It
    does not enter the TFR base. No mileage rate is inferred.

    Attributes:
        event_date: Date the block of days is attributed to.
        days: Days of trasferta, at least 1 and at most 31; up to 366 with
            ``not_travelled``.
        outside_municipality: Whether the trasferta is outside the comune of
            the place of work: within it no part is exempt.
        meals_lodging: ``"one"`` when meals or lodging are reimbursed or
            provided free, ``"both"`` when both are, ``"none"`` otherwise:
            the cap is reduced by one third or by two thirds.  Required:
            ``"none"`` gives the largest exemption.
        daily_amount: Allowance paid for each day in EUR, above 0; ``None``
            takes the CCNL amount for :attr:`hours_away`.
        hours_away: Hours away of each day, read with ``daily_amount``
            ``None`` to select the CCNL span.
        not_travelled: Whether the days are those the worker was not sent
            travelling, of the period agreed in the hiring letter: the CCNL
            pays a share of ``daily_amount``, the whole diaria, as ordinary
            taxable pay (Commercio, operatori di vendita art. 11: 2/5).
        tfr_base: What enters the TFR base: ``"none"``, ``"whole"``, or
            ``"above_exempt"`` (the part above the exemption); ``None``
            takes the CCNL rule, required without one (Commercio, operatori di
            vendita art. 11: half of the diaria, or the taxable part if larger).
        abroad: Whether the trasferta is abroad, with the higher cap.
        trasfertista: Whether the worker is bound by contract to work in
            places always different (art. 51 c. 6 TUIR, 50% exempt):
            not supported, the event is rejected.
        mission_hours: Total hours of a mission, for CCNLs with mission-duration
            rather than daily-hours bands; may exceed 24. Where the CCNL pays
            the mission as a whole (Forze di polizia), the event is one
            mission and ``days`` are the dates it touches.
        habitual_travel: Whether duties require habitual travel for CCNL rates;
            distinct from the fiscal status ``trasfertista``.
        mission_over_month: Whether the mission exceeds one calendar month;
            determined by the caller from the actual start and end dates.
        mission_over_two_months: Whether it exceeds two calendar months.
        destination_population: Inhabitants of the mission destination, if
            stated for an allowance table that distinguishes town sizes.
        meals: Meals of each day the CCNL quota is due for (0 to 2), for a
            CCNL that pays by meals and lodging; ``None`` otherwise.
        overnight: Whether the day, or the mission, has an overnight stay
            away: the overnight quota with ``meals``, or the fact a CCNL
            diaria depends on.
        company_dormitory: Whether an overnight stay uses a company dormitory.
            The default leaves the ordinary overnight share in place. This
            fact does not determine the fiscal treatment of lodging.
        reduced_diaria: A qualifying on-shift absence of ASSTRA train, navigation
            or extra-urban bus travelling staff: ``"continuous"`` or
            ``"non_continuous"`` (no uninterrupted stay of at least two hours
            at the residence). State ``hours_away`` net of any hours between
            01:00 and 05:00 when an eligible ``overnight`` is stated. Report
            at most one reduced diaria and overnight per 24-hour period and
            use ordinary travel events from the second continuous period.
            ``None`` keeps the ordinary travel rule.
        breakfast: Whether each day includes an eligible breakfast, separate
            from the lunch and dinner count.
        agreed_at_hiring: Whether the hiring letter provides for the duty to
            travel, read by a CCNL that pays a share of the daily minimum
            (Lavoro domestico art. 33 c. 2: no diaria "nel caso in cui il
            relativo obbligo fosse stato contrattualmente previsto nella
            lettera di assunzione"); ``None`` when not stated, which such a
            CCNL rejects.
        mission_days: Calendar days of the whole mission, read by a CCNL that
            pays only a mission of several days (AGIDAE Scuola art. 36 c. 2),
            which rejects ``None``.
        mission_day: Day of the mission, counted from 1, the first day of
            the block is, read by a CCNL whose share of the daily pay steps
            down with the days of the mission (Tessile moda artigianato art.
            85, vetro impiegati), which rejects ``None``; the block must not
            cross a day the share changes on.
        distance_km: Kilometres of the trip, read by a CCNL with bands by
            distance (Contoterzismo art. 25), which rejects ``None``.
        board_in_kind: Whether board and lodging are agreed in kind, at par
            with those of the travellers, read by a CCNL that then pays
            bands of hours away in place of its quotas (Autorimesse art.
            22); ``None`` when not stated, which such a CCNL rejects.
        rest_day_part: Whether the mission starts before 18.00 or ends after
            13.00 on a non-working day (Energia art. 42: one more quota).
        fuel_mileage: Certification of an authorised journey paid by a fuel
            price formula. For this event ``distance_km`` is the reimbursable
            total travelled and no meals, lodging or other payment is stated.
        documented_refund: The approved actual expense on a separate event;
            ``None`` for a daily allowance or a mileage payment.
        documented_expenses: Documented board and lodging of each day, of
            which a CCNL pays a share (Tabacco art. 36: 20%).
        eligible_meal_expenses: Approved documented meal cost per day, excluding
            lodging and meeting any traceability requirements for exemption.
        special_mission: An approved mission earning a flat allowance instead
            of expense reimbursements because meal or lodging facilities are absent.
        travel_hours: Hours of travel outside the working hours of the day
            (Laterizi art. 89 lett. a: 35% of the hourly pay); each day of
            the block has them, so a mission states their mean. They are not
            paid as overtime too (Forze di polizia: 8.00 euro an hour).
        travel_hours_at_work: Hours of travel of the day within the working
            hours, already in the monthly pay; read by a CCNL that pays
            whole the first hours of travel of a day (Terme art. 40 II).
        night_overlap: Whether the absence of the day overlaps, even in
            part, the night hours (Logistica art. 16: the night allowance).
        worked_hours: Hours worked on a day of trasferta that ends within
            the day, read by a CCNL that pays a share of the hourly pay for
            each (Legno-lapidei artigianato art. 48 A 4: 15%), and any day
            with a ``host_province``.
        host_province: Province the days are worked in (ISO 3166-2:IT), for a
            CCNL that keeps the pay at the one there (Edilizia ANCE art. 21).
        harsh_site: Whether the place is in the high mountains or underground,
            read by a CCNL that raises its amounts there (Federmeccanica art.
            7: 10%).
        sick_days: Of ``days``, those of illness or injury away, read by a
            CCNL that limits them (Federmeccanica art. 7: ten).
        sick_days_before: Days of the same illness away already paid by
            another event of the run or by an earlier run.
        relocation: Whether the days are those of a transfer of the place of
            work (trasferimento, Commercio art. 186), paid the CCNL diaria
            "per il tempo strettamente necessario al trasloco" and taxed as
            art. 51 c. 7 TUIR: half exempt up to a yearly total.
        dependants: Eligible family members other than children moving with
            the worker, each paid the applicable share of the transfer diaria.
        dependent_children: Dependent children moving with the worker, each
            paid the CCNL share of it.
        trip_pay: Pay of the trips of the block agreed under a CCNL that lets
            the parties pay by the trip (Logistica, linee guida A): it holds
            the overtime and the flat trasferta, stated in ``daily_amount``
            and never paid less.  The days then have no overtime of their own.
        relocation_exempt_used: Part of the allowances of the same transfer
            already left out of the income in earlier runs of the tax year.

    Raises:
        InvalidInputError: When a field is invalid, ``trasfertista`` is
            ``True``, or days not travelled are outside the comune or of a
            transfer.  The facts the CCNL diaria needs (hours away, meals,
            the overnight stay) are checked by the run, against the CCNL.
    """

    event_date: date
    days: int
    outside_municipality: bool
    meals_lodging: Literal["none", "one", "both"]
    daily_amount: Decimal | None = None
    hours_away: Decimal | None = None
    tfr_base: Literal["none", "whole", "above_exempt"] | None = None
    abroad: bool = False
    trasfertista: bool = False
    mission_hours: Decimal | None = None
    habitual_travel: bool = False
    mission_over_month: bool = False
    mission_over_two_months: bool = False
    meals: int | None = None
    overnight: bool | None = None
    agreed_at_hiring: bool | None = None
    mission_days: int | None = None
    mission_day: int | None = None
    distance_km: Decimal | None = None
    board_in_kind: bool | None = None
    rest_day_part: bool | None = None
    documented_expenses: Decimal | None = None
    mileage_reimbursement: Decimal | None = None
    travel_hours: Decimal | None = None
    travel_hours_at_work: Decimal | None = None
    night_overlap: bool | None = None
    worked_hours: Decimal | None = None
    relocation: bool = False
    dependants: int = 0
    dependent_children: int = 0
    relocation_exempt_used: Decimal = _ZERO
    not_travelled: bool = False
    harsh_site: bool = False
    sick_days: int = 0
    sick_days_before: int = 0
    trip_pay: Decimal | None = None
    host_province: str | None = None
    destination_population: int | None = None
    documented_refund: DocumentedRefund | None = None
    eligible_meal_expenses: Decimal | None = None
    special_mission: bool = False
    breakfast: bool = False
    fuel_mileage: FuelMileage | None = None
    company_dormitory: bool = False
    reduced_diaria: Literal["continuous", "non_continuous"] | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "travel_allowance"
        name = "TravelAllowanceEvent"
        require_date(self.event_date, f"{name}.event_date", feature=feature)
        most_days = 366 if self.not_travelled else 31
        require_int(
            self.days, f"{name}.days", feature=feature, minimum=1, maximum=most_days
        )
        require_decimal(
            self.daily_amount,
            f"{name}.daily_amount",
            feature=feature,
            positive=True,
            optional=True,
        )
        _check_mileage(self)
        _check_fuel_mileage(self)
        _check_documented_refund(self)
        require_decimal(
            self.trip_pay,
            f"{name}.trip_pay",
            feature=feature,
            positive=True,
            optional=True,
        )
        _check_trips(self)
        check_province_code(self.host_province, f"{name}.host_province", feature)
        for hours, most in _TRAVEL_SPANS:
            require_decimal(
                getattr(self, hours),
                f"{name}.{hours}",
                feature=feature,
                minimum=_ZERO,
                maximum=most,
                optional=True,
            )
        require_decimal(
            self.relocation_exempt_used,
            f"{name}.relocation_exempt_used",
            feature=feature,
            minimum=_ZERO,
        )
        for count, low, high in (
            ("sick_days", 0, self.days),
            ("sick_days_before", 0, None),
            ("dependants", 0, 20),
            ("dependent_children", 0, 20),
            ("meals", 0, 2),
            ("mission_days", 1, None),
            ("mission_day", 1, None),
            ("destination_population", 0, None),
        ):
            require_int(
                getattr(self, count),
                f"{name}.{count}",
                feature=feature,
                minimum=low,
                maximum=high,
                optional=not count.startswith("sick"),
            )
        for fact in (
            "overnight",
            "agreed_at_hiring",
            "board_in_kind",
            "rest_day_part",
            "night_overlap",
        ):
            if getattr(self, fact) is not None:
                require_bool(getattr(self, fact), f"{name}.{fact}", feature=feature)
        for flag in (*_TRAVEL_FLAGS, "mission_over_month", "mission_over_two_months"):
            require_bool(getattr(self, flag), f"{name}.{flag}", feature=feature)
        _check_mission_payment(self)
        self._check_choices(name, feature)
        if not self.relocation and (
            self.dependants or self.dependent_children or self.relocation_exempt_used
        ):
            msg = "the family and the used exemption are facts of a transfer"
            raise InvalidInputError(msg, field=f"{name}.relocation", feature=feature)
        if self.not_travelled and (self.outside_municipality or self.relocation):
            msg = "days not travelled are neither outside the comune nor of a transfer"
            raise InvalidInputError(msg, field=f"{name}.not_travelled", feature=feature)
        if self.trasfertista:
            msg = (
                "TravelAllowanceEvent.trasfertista: the allowance of a worker "
                "bound to always different places is 50% income (art. 51 c. 6 "
                "TUIR), not supported; pass it as a bonus with its taxable half"
            )
            raise InvalidInputError(msg, field=f"{name}.trasfertista", feature=feature)

    def _check_choices(self, name: str, feature: str) -> None:
        """Validate the choices supplied on the event."""
        require_choice(
            self.meals_lodging, _MEALS_LODGING, f"{name}.meals_lodging", feature=feature
        )
        if self.tfr_base is not None:
            require_choice(
                self.tfr_base, _TFR_BASES, f"{name}.tfr_base", feature=feature
            )
        if self.reduced_diaria is not None:
            require_choice(
                self.reduced_diaria,
                ("continuous", "non_continuous"),
                f"{name}.reduced_diaria",
                feature=feature,
            )
