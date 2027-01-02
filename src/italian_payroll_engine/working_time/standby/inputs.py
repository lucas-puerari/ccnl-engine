"""The standby (reperibilità) event of a run."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import (
    parse_enum,
    require_date,
    require_decimal,
    require_int,
)

if TYPE_CHECKING:
    from datetime import date

_ZERO = Decimal(0)
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)

__all__ = ["StandbyEvent", "StandbyKind"]


class StandbyKind(StrEnum):
    """Unit of a standby period, selecting the CCNL rate.

    Attributes:
        HOURS: Hours of standby, paid at the working-day rate per hour.
        HOLIDAY_HOURS: Hours on a public holiday or qualifying weekly rest
            day, where the CCNL prices them through ``hour_shares`` or
            ``holiday_turn_multiplier``.
        WORKED_DAY: Day of 16 hours on a working day.
        REST_DAY: Day of 24 hours on a rest day.
        HOLIDAY: Day of 24 hours on a public holiday.
        WEEK: Week of 6 days.
        WEEK_HOLIDAY: Week of 6 days with a public holiday.
        WEEK_HOLIDAY_REST_DAY: Week of 6 days with a public holiday and a
            rest day.
        NIGHT: Night of standby spent at the workplace, paid a flat amount
            each (``StandbyRules.night_rate``).
        RESIDENTIAL_DAY: Day of occasional standby with the duty to reside
            in the facility, paid a flat amount each
            (``StandbyRules.residential_day_rate``; RSA AIOP art. 60: up to
            10 days a month, beyond them a residential month).
        RESIDENTIAL_MONTH: Month of programmed standby with the duty to
            reside in the facility, paid a flat amount
            (``StandbyRules.residential_month_rate``; RSA AIOP art. 60:
            "un'indennità fissa mensile lorda di euro 79,47").
        MONTH: Whole month of standby, paid a share of the monthly pay
            (``StandbyHourShares.month``; Farmacie art. 20: 10%).
    """

    HOURS = "hours"
    HOLIDAY_HOURS = "holiday_hours"
    WORKED_DAY = "worked_day"
    REST_DAY = "rest_day"
    HOLIDAY = "holiday"
    WEEK = "week"
    WEEK_HOLIDAY = "week_holiday"
    WEEK_HOLIDAY_REST_DAY = "week_holiday_rest_day"
    NIGHT = "night"
    RESIDENTIAL_DAY = "residential_day"
    RESIDENTIAL_MONTH = "residential_month"
    MONTH = "month"


@dataclass(frozen=True)
class StandbyEvent:
    """Standby (reperibilità) paid at the CCNL rates of the worker's level.

    The time of the intervention is not standby: it is paid as overtime or
    ordinary hours with its own event.

    Attributes:
        event_date: Date the standby is attributed to: the rates in force
            on it apply.
        kind: Unit of the standby.
        quantity: Hours, days or weeks of the unit, above 0.
        calls: Calls followed by an intervention, each paid the CCNL fee.
        travel_hours: Hours from the calls to the place of the intervention
            and back, which a CCNL pays a share of the hour (Federmeccanica
            art. 6: 85%); ``0`` for interventions from remote, ``None`` when
            not stated.
    """

    event_date: date
    kind: StandbyKind
    quantity: Decimal
    calls: int = 0
    travel_hours: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "standby"
        require_date(self.event_date, "StandbyEvent.event_date", feature=feature)
        object.__setattr__(
            self,
            "kind",
            parse_enum(self.kind, StandbyKind, "StandbyEvent.kind", feature=feature),
        )
        require_decimal(
            self.quantity,
            "StandbyEvent.quantity",
            feature=feature,
            positive=True,
            maximum=_HOURS_IN_A_MONTH,
        )
        require_int(self.calls, "StandbyEvent.calls", feature=feature, minimum=0)
        require_decimal(
            self.travel_hours,
            "StandbyEvent.travel_hours",
            feature=feature,
            minimum=_ZERO,
            maximum=_HOURS_IN_A_MONTH,
            optional=True,
        )
