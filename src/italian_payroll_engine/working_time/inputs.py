"""Work-time supplement events: overtime, night, holiday and shift work."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_decimal,
)
from italian_payroll_engine.working_time.supplement.validators import check_supplement
from italian_payroll_engine.working_time.types import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)

if TYPE_CHECKING:
    from datetime import date

_ZERO = Decimal(0)
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)
_FLAGS = ("in_periodic_shift", "non_occasional", "banked", "third_shift_week")

__all__ = [
    "HolidayWorkEvent",
    "HolidayWorkKind",
    "NightShiftEvent",
    "OvertimeEvent",
    "OvertimeKind",
    "ShiftKind",
    "ShiftWorkEvent",
]


@dataclass(frozen=True)
class OvertimeEvent:
    """Overtime hours: INPS + IRPEF on the gross, TFR as the CCNL says.

    Attributes:
        event_date: Calendar date the overtime was worked; the events of one
            date fill in order the daily tiers of the CCNL.
        hours: Overtime hours, above 0 and at most 744 (a month of 31 days).
        hourly_rate: Base hourly rate in EUR, above 0; ``None``: the CCNL's.
        multiplier: Overtime multiplier applied to the hourly rate (e.g.
            ``1.25`` for 25% supplement), at least 0 (Commercio art. 149).
            ``None`` derives it from the CCNL band of ``kind`` as ``1 +
            band``; the run is rejected when the CCNL has no single
            percentage band for it.  An explicit value prevails.
        kind: When the hours were worked, selecting the CCNL band.
        non_occasional: Whether the overtime is worked 'a titolo non
            occasionale', which a CCNL may count in the TFR (operai agricoli
            OTD: 10%) and the law does; ``None`` counts as occasional.
        banked: Whether the worker elected compensatory rest for these hours.
            Only an agreement with an overtime bank rule can pay the premium
            alone; the hours accrue to the account of the CCNL, if any.
        weekly_hours_before: Total hours already worked in the week before
            this event, its own left out, which split it among weekly tiers.
        exempt_quota_hours_before: Overtime hours worked earlier in the
            calendar year under the CCNL regime of the 'quote esenti'
            (Federmeccanica art. 7); ``None`` for overtime outside it.
        in_periodic_shift: Whether the worker is a turnista, which chooses
            the yearly exempt quota; ``None`` when not stated.
        supplementary_hours_before: Part-time supplementary hours worked
            earlier in the period of the CCNL limit (year or month).
        agreed_annual_hours: Annual part-time hours, which set that share.
        multiweek_hours_before: Hours of the multi-week schedule worked
            earlier in its period (at most 12 months), for rising premiums.
        daily_hours_before: Hours already worked in the day before this event,
            ordinary and overtime, for tiers on them (Portieri art. 53 c. 2).
        yearly_overtime_hours_before: The year's earlier hours of the kind.
        weekly_supplementary_hours_before: The week's, or overtime counted alike.
        annual_overtime_hours_before: The same of every kind, for a yearly
            limit (ANCE art. 19: 250 hours); ``None`` checks no limit.
        agreed_monthly_hours: Agreed part-time hours for a monthly share.
        third_shift_week: Whether a worker who rotates is on the third shift that
            week, where a CCNL has another hour (Area comunicazione art. 60: the
            month over 156); ``None`` pays the hour of the other weeks, with a notice.
    """

    event_date: date
    hours: Decimal
    hourly_rate: Decimal | None = None
    multiplier: Decimal | None = None
    kind: OvertimeKind = OvertimeKind.WEEKDAY
    non_occasional: bool | None = None
    banked: bool = False
    weekly_hours_before: Decimal | None = None
    exempt_quota_hours_before: Decimal | None = None
    in_periodic_shift: bool | None = None
    supplementary_hours_before: Decimal | None = None
    agreed_annual_hours: Decimal | None = None
    multiweek_hours_before: Decimal | None = None
    yearly_overtime_hours_before: Decimal | None = None
    annual_overtime_hours_before: Decimal | None = None
    daily_hours_before: Decimal | None = None
    weekly_supplementary_hours_before: Decimal | None = None
    third_shift_week: bool | None = None
    agreed_monthly_hours: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "overtime"
        require_date(self.event_date, "OvertimeEvent.event_date", feature=feature)
        require_decimal(
            self.hours,
            "OvertimeEvent.hours",
            feature=feature,
            positive=True,
            maximum=_HOURS_IN_A_MONTH,
        )
        require_decimal(
            self.hourly_rate,
            "OvertimeEvent.hourly_rate",
            feature=feature,
            positive=True,
            optional=True,
        )
        for name in (
            "multiplier",
            "weekly_hours_before",
            "exempt_quota_hours_before",
            "supplementary_hours_before",
            "agreed_annual_hours",
            "agreed_monthly_hours",
            "multiweek_hours_before",
            "yearly_overtime_hours_before",
            "annual_overtime_hours_before",
            "daily_hours_before",
            "weekly_supplementary_hours_before",
        ):
            require_decimal(
                getattr(self, name),
                f"OvertimeEvent.{name}",
                feature=feature,
                minimum=_ZERO,
                optional=True,
            )
        for name in _FLAGS:
            value = getattr(self, name)
            if value is not None:
                require_bool(value, f"OvertimeEvent.{name}", feature=feature)
        kind = parse_enum(
            self.kind, OvertimeKind, "OvertimeEvent.kind", feature=feature
        )
        object.__setattr__(self, "kind", kind)


@dataclass(frozen=True)
class NightShiftEvent:
    """Night-work supplement: INPS + IRPEF on the supplement amount.

    Ordinary night work (D.Lgs. 66/2003 art. 1 c. 2 and the CCNL), within
    the substitute tax cap; night overtime is an :class:`OvertimeEvent`.

    Attributes:
        event_date: Calendar date the night hours were worked.
        supplement_amount: Supplement for the night hours in EUR, >= 0;
            reported as caller-supplied.  ``None`` (the default) derives it from
            the CCNL night band and hourly base, ``hours`` required.
        hours: Ordinary night hours, above 0 and at most 744.
        before_22: Whether the hours fall before 22:00, which a CCNL may pay
            at a lower night rate (Confapi art. 29 row b).
        shifts: Night turns worked, for a CCNL that pays the turn (scuola
            Tabella E1.8).
        service: The kind of night service, by the code of the CCNL band, for
            a CCNL that pays it by the service (Farmacie art. 19: ``doors_open``).
        regular: Whether the work is not occasional, which puts its pay in the
            TFR of a CCNL silent on it; ``None`` counts as occasional.
        third_shift_week: As :attr:`OvertimeEvent.third_shift_week`.
    """

    event_date: date
    supplement_amount: Decimal | None = None
    hours: Decimal | None = None
    before_22: bool = False
    shifts: int | None = None
    service: str | None = None
    regular: bool | None = None
    third_shift_week: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        check_supplement(
            self.event_date,
            self.supplement_amount,
            self.hours,
            "NightShiftEvent",
            "night_shift",
            self.shifts,
            self.service,
            self.regular,
            self.third_shift_week,
        )
        require_bool(self.before_22, "NightShiftEvent.before_22", feature="night_shift")


@dataclass(frozen=True)
class HolidayWorkEvent:
    """Holiday or weekly rest-day supplement: INPS + IRPEF on the supplement.

    Public holidays and weekly rest days as the CCNL names them, within the
    substitute tax cap.

    Attributes:
        event_date: Calendar date the holiday or rest day was worked.
        supplement_amount: Supplement for the day in EUR, >= 0; reported as
            caller-supplied.  ``None`` (the default) derives it from the
            CCNL band of ``kind`` and hourly base, ``hours`` required.
        hours: Hours worked that day, above 0 and at most 744.
        kind: Which holiday or rest-day work the hours are.
        in_periodic_shift: Whether the worker is a turnista, required only by
            bands excluding such workers, even for hours outside a turn.
        shifts: Turns worked that day, for a CCNL that pays the turn (scuola).
        service: The band of a CCNL that pays it by the service (Farmacie).
        regular: Whether the work is not occasional, which puts its pay in the
            TFR of a CCNL silent on it; ``None`` counts as occasional.
        third_shift_week: As :attr:`OvertimeEvent.third_shift_week`.
        unrested_hours: Hours of earlier holiday work left without rest at the
            contractual deadline. State only in the settlement month, with
            the due date as ``event_date``; omit hours, shifts and premium.
    """

    event_date: date
    supplement_amount: Decimal | None = None
    hours: Decimal | None = None
    kind: HolidayWorkKind = HolidayWorkKind.HOLIDAY
    in_periodic_shift: bool | None = None
    shifts: int | None = None
    service: str | None = None
    regular: bool | None = None
    third_shift_week: bool | None = None
    unrested_hours: Decimal | None = None

    def _check_rest_settlement(self) -> None:
        """Reject mixed claims for the original work and the later payment.

        Raises:
            InvalidInputError: When the settlement hours accompany a work claim.
        """
        field = "HolidayWorkEvent.unrested_hours"
        require_decimal(
            self.unrested_hours,
            field,
            feature="holiday_work",
            positive=True,
            maximum=_HOURS_IN_A_MONTH,
            optional=True,
        )
        if self.unrested_hours is not None and (
            self.hours,
            self.shifts,
            self.supplement_amount,
        ) != (None, None, None):
            msg = (
                "Report unrested hours in a separate settlement event, "
                "without hours, shifts or supplement_amount"
            )
            raise InvalidInputError(msg, field=field, feature="holiday_work")

    def __post_init__(self) -> None:  # noqa: D105
        feature = "holiday_work"
        self._check_rest_settlement()
        check_supplement(
            self.event_date,
            self.supplement_amount,
            self.unrested_hours if self.hours is None else self.hours,
            "HolidayWorkEvent",
            feature,
            self.shifts,
            self.service,
            self.regular,
            self.third_shift_week,
        )
        kind = parse_enum(
            self.kind, HolidayWorkKind, "HolidayWorkEvent.kind", feature=feature
        )
        object.__setattr__(self, "kind", kind)
        if self.in_periodic_shift is not None:
            require_bool(
                self.in_periodic_shift,
                "HolidayWorkEvent.in_periodic_shift",
                feature=feature,
            )


@dataclass(frozen=True)
class ShiftWorkEvent:
    """Shift-work allowance: INPS + IRPEF on the supplement amount.

    Covers the indennita di turno and the other shift-work pay set by the
    CCNL, within the substitute tax cap.

    Attributes:
        event_date: Calendar date the shift was worked.
        supplement_amount: Shift allowance in EUR, >= 0; reported as
            caller-supplied.  ``None`` (the default) derives it from the
            CCNL band of ``kind`` and hourly base, both then required.
        hours: Hours of the shift, above 0 and at most 744.
        kind: The shift of the rotation; ``None`` when not stated.
        shifts: Days of shift worked (Sanità); 0 on a paid day off (Chimica PMI).
        service: The kind of rotation, by the code of the CCNL band (Mobilità AF).
        regular: Whether the work is not occasional, which puts its pay in the
            TFR of a CCNL silent on it; ``None`` counts as regular.
    """

    event_date: date
    supplement_amount: Decimal | None = None
    hours: Decimal | None = None
    kind: ShiftKind | None = None
    shifts: int | None = None
    service: str | None = None
    regular: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "shift_work"
        check_supplement(
            self.event_date,
            self.supplement_amount,
            self.hours,
            "ShiftWorkEvent",
            feature,
            self.shifts,
            self.service,
            self.regular,
        )
        if self.kind is not None:
            kind = parse_enum(
                self.kind, ShiftKind, "ShiftWorkEvent.kind", feature=feature
            )
            object.__setattr__(self, "kind", kind)
