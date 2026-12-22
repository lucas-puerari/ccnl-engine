"""Position of an overtime event among the overtime hours of its day.

A daily tier starts after a number of overtime hours of the same day
(Federmeccanica art. 7: "prime due ore", "ore successive").  The position
comes from the overtime events of the run, never from the caller:

- the hours of the events of one date are counted in the order the run lists
  them, so a second event of the day starts where the first ended;
- every hour of straordinario counts, by day, at night, on Saturday, Sunday,
  a rest day or a holiday, at the caller's multiplier or banked for rest: a
  night hour after two daytime ones is past the first two of the day.  The
  supplementary, elastic, multi-week and teaching hours do not count;
- more than 24 overtime hours on one date are not the hours of a day but a
  total put on a date: the event has no daily position;
- a threshold on the hours *worked* in the day (:attr:`DailyCount.WORKED`)
  has no position: the events do not carry the ordinary hours of the day.
"""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from ccnl_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from ccnl_engine.event.facade import OvertimeEvent

__all__ = ["DailyCount", "daily_hours_before"]

_HOURS_IN_A_DAY = Decimal(24)
_COUNTED = frozenset({
    OvertimeKind.WEEKDAY,
    OvertimeKind.NIGHT,
    OvertimeKind.HOLIDAY,
    OvertimeKind.REST_DAY,
    OvertimeKind.SATURDAY,
    OvertimeKind.SUNDAY,
    OvertimeKind.NIGHT_HOLIDAY,
    OvertimeKind.NIGHT_SUNDAY,
})


class DailyCount(StrEnum):
    """Which hours of the day a daily threshold counts.

    Attributes:
        OVERTIME: The overtime hours of the day, of every kind.
        WORKED: Every hour worked in the day, the ordinary ones included
            (Portieri art. 53: "fino alla nona ora giornaliera").
    """

    OVERTIME = "overtime"
    WORKED = "worked"


def daily_hours_before(
    event: OvertimeEvent, events: tuple[OvertimeEvent, ...]
) -> Decimal | None:
    """Return the overtime hours worked on the day of ``event`` before it.

    Args:
        event: One of ``events``, the same object.
        events: The overtime events of the run, in the order they are listed.

    Returns:
        The hours of the earlier events of its date; ``None`` when the date
        holds more than 24 hours or ``event`` is not one of the counted ones.
    """
    day = [e for e in events if e.event_date == event.event_date and e.kind in _COUNTED]
    if sum((e.hours for e in day), Decimal(0)) > _HOURS_IN_A_DAY:
        return None
    before = Decimal(0)
    for earlier in day:
        if earlier is event:
            return before
        before += earlier.hours
    return None
