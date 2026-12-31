"""Work done apart from the normal hours, as the caller states it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import parse_enum, require_date, require_decimal

if TYPE_CHECKING:
    from datetime import date

__all__ = ["SeparateWorkEvent", "SeparateWorkKind", "SeparateWorkTime"]

_FEATURE = "overtime"
_NAME = "SeparateWorkEvent"
#: Hours of a day: the event is one piece of work of one day.
_HOURS_IN_A_DAY = Decimal(24)


class SeparateWorkKind(StrEnum):
    """Why the work stands apart from the normal hours.

    Attributes:
        DETACHED_OVERTIME: Overtime not joined to the normal hours of the day.
        ON_CALL_REMOTE: Work from remote on a call during a standby.
        ON_CALL_ON_SITE: Work at the place of the call during a standby.
        ADDITIONAL_SERVICE: Approved additional services, distinct from overtime.
        TEACHING_OUTSIDE_HOURS: Teaching outside the ordinary schedule.
        TEACHING_INSIDE_HOURS: Teaching in the schedule with eligible preparation.
    """

    DETACHED_OVERTIME = "detached_overtime"
    ON_CALL_REMOTE = "on_call_remote"
    ON_CALL_ON_SITE = "on_call_on_site"
    ADDITIONAL_SERVICE = "additional_service"
    TEACHING_OUTSIDE_HOURS = "teaching_outside_hours"
    TEACHING_INSIDE_HOURS = "teaching_inside_hours"


class SeparateWorkTime(StrEnum):
    """When the work is done, by the hours the CCNL sets for the clause.

    Attributes:
        DAY: Outside the night hours of the clause, on a working day.
        NIGHT: In the night hours of the clause.
        HOLIDAY: On a holiday.
        SATURDAY: On Saturday.
        REST: On the weekly rest day.
        NIGHT_HOLIDAY: At night on a holiday or the weekly rest day.
    """

    DAY = "day"
    NIGHT = "night"
    HOLIDAY = "holiday"
    SATURDAY = "saturday"
    REST = "rest"
    NIGHT_HOLIDAY = "night_holiday"


@dataclass(frozen=True)
class SeparateWorkEvent:
    """One piece of work the CCNL pays apart from the ordinary overtime.

    Informatica PMI (Unimatica) art. 41: "straordinario non collegato con
    normale orario lavoro [...] con minimo di due ore di retribuzione"; art. 98:
    the work done on a call during a standby.  The standby itself is a
    ``StandbyEvent``.

    Attributes:
        event_date: Day the work starts on.
        hours: Hours worked, above 0 and at most 24.
        kind: Why the work stands apart.
        time: When it is done; two events when it spans two of them.

    Raises:
        InvalidInputError: When a field is not of its type or out of range.
    """

    event_date: date
    hours: Decimal
    kind: SeparateWorkKind
    time: SeparateWorkTime = SeparateWorkTime.DAY

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=_FEATURE)
        require_decimal(
            self.hours,
            f"{_NAME}.hours",
            feature=_FEATURE,
            positive=True,
            maximum=_HOURS_IN_A_DAY,
        )
        for name, enum in (("kind", SeparateWorkKind), ("time", SeparateWorkTime)):
            value = parse_enum(
                getattr(self, name), enum, f"{_NAME}.{name}", feature=_FEATURE
            )
            object.__setattr__(self, name, value)
