"""The hours of work asked for in a night of presence."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import (
    reject,
    require_bool,
    require_date,
    require_decimal,
    require_str,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = ["FEATURE", "PresenceWorkEvent"]

#: Capability of the pay.
FEATURE = "presence_work"
#: Hours of one day within the span of a presence, 21 to 8.
_SPAN = Decimal(11)
#: Hours of one day between 22 and 6.
_NIGHT = Decimal(8)


@dataclass(frozen=True, slots=True)
class PresenceWorkEvent:
    """Work other than the presence, asked for in a night of presence.

    Lavoro domestico art. 11 c. 2: it is not overtime, and it is paid on top
    of the presence at the hourly pay of the level of that work.  State one
    event for the hours of each day: a night crosses midnight.

    Attributes:
        event_date: Day the hours were worked.
        hours: Hours worked, above zero and at most the 11 of a day within
            the span of a presence.
        night_hours: Those of them between 22 and 6, zero to ``hours`` and
            at most the 8 of a day.
        level_code: Level of the work done, not that of the presence.
        rest_day_or_holiday: Whether the day is the weekly rest of Sunday
            (or the day that replaces it) or a holiday of the CCNL.

    Raises:
        InvalidInputError: When a field is outside its values.
    """

    event_date: date
    hours: Decimal
    night_hours: Decimal
    level_code: str
    rest_day_or_holiday: bool

    def __post_init__(self) -> None:  # noqa: D105
        owner = "PresenceWorkEvent"
        require_date(self.event_date, f"{owner}.event_date", feature=FEATURE)
        require_decimal(
            self.hours,
            f"{owner}.hours",
            feature=FEATURE,
            positive=True,
            maximum=_SPAN,
        )
        path = f"{owner}.night_hours"
        require_decimal(
            self.night_hours,
            path,
            feature=FEATURE,
            minimum=Decimal(0),
            maximum=_NIGHT,
        )
        if self.night_hours > self.hours:
            reject(
                path,
                f"at most the {self.hours} hours worked",
                self.night_hours,
                feature=FEATURE,
            )
        require_str(self.level_code, f"{owner}.level_code", feature=FEATURE)
        require_bool(
            self.rest_day_or_holiday, f"{owner}.rest_day_or_holiday", feature=FEATURE
        )
