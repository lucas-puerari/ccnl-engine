"""Position of an overtime event among the hours of its day.

A daily tier starts after a number of overtime hours of the same day
(Federmeccanica art. 7: "prime due ore", "ore successive").  That position
comes from the overtime events of the run, never from the caller:

- the hours of the events of one date are counted in the order the run lists
  them, so a second event of the day starts where the first ended;
- every hour of straordinario counts, by day, at night, on Saturday, Sunday,
  a rest day or a holiday, at the caller's multiplier or banked for rest: a
  night hour after two daytime ones is past the first two of the day.  The
  supplementary, elastic, multi-week and teaching hours do not count;
- more than 24 overtime hours on one date are not the hours of a day but a
  total put on a date: the event has no daily position.

A tier on the hours *worked* in the day (:attr:`DailyCount.WORKED`) needs the
ordinary hours too.  They are:

- the hours the event states (``OvertimeEvent.daily_hours_before``), which
  also place the later events of its date;
- for overtime of the weekly rest day (the kind ``REST_DAY``, or
  ``NIGHT_HOLIDAY`` on that day of the week), the hours of holiday work of the
  date: nothing else is worked before the overtime, and an event of holiday
  work and one of overtime are different hours, each paid with its own premium;
- not known otherwise, since the contracted hours do not say the hours worked
  (a permit, another schedule): the tier has no position.

A band of the overtime added to a night shift (Terme art. 24, row 9: "in
aggiunta al lavoro notturno di 8 ore iniziato alle 22") reads the night shifts
of the run (:func:`follows_night_shift`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from enum import StrEnum
from itertools import takewhile
from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.event_kinds import OvertimeKind, ShiftKind

if TYPE_CHECKING:
    from italian_payroll_engine.employment.rest_day.inputs import Weekday
    from italian_payroll_engine.event.facade import (
        HolidayWorkEvent,
        OvertimeEvent,
        ShiftWorkEvent,
    )

__all__ = [
    "DailyCount",
    "DayEvents",
    "daily_hours_before",
    "daily_overtime_before",
    "follows_night_shift",
    "shift_known",
]

_HOURS_IN_A_DAY = Decimal(24)
COUNTED = frozenset({
    OvertimeKind.WEEKDAY,
    OvertimeKind.NIGHT,
    OvertimeKind.HOLIDAY,
    OvertimeKind.HOLIDAY_COMPENSATORY_REST,
    OvertimeKind.REST_DAY,
    OvertimeKind.SATURDAY,
    OvertimeKind.SUNDAY,
    OvertimeKind.NIGHT_HOLIDAY,
    OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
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


@dataclass(frozen=True)
class DayEvents:
    """The work of a run that places an overtime event in its day.

    Attributes:
        overtime: The overtime events, in the order the run lists them.
        holiday_work: The holiday and rest-day work.
        rest_day: Day of the weekly rest; ``None`` when not known.
        shifts: The shift work.
        supplementary_week: Hours the contract of a part time leaves up to the
            full time in a week; ``None`` when not known.
    """

    overtime: tuple[OvertimeEvent, ...] = ()
    holiday_work: tuple[HolidayWorkEvent, ...] = ()
    rest_day: Weekday | None = None
    shifts: tuple[ShiftWorkEvent, ...] = ()
    supplementary_week: Decimal | None = None


def daily_overtime_before(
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
    day = [e for e in events if e.event_date == event.event_date and e.kind in COUNTED]
    if sum((e.hours for e in day), Decimal(0)) > _HOURS_IN_A_DAY:
        return None
    before = Decimal(0)
    for earlier in day:
        if earlier is event:
            return before
        before += earlier.hours
    return None


def daily_hours_before(event: OvertimeEvent, day: DayEvents) -> Decimal | None:
    """Return the hours worked on the day of ``event`` before it.

    Args:
        event: One of ``day.overtime``, the same object.
        day: The work of the run.

    Returns:
        The stated hours, or those of the last event of the date that states
        them, or of the rest day, with the overtime in between; ``None`` when
        none is known, for more than 24 hours at the end of the event, and
        where :func:`daily_overtime_before` is.
    """
    if daily_overtime_before(event, day.overtime) is None:
        return None
    worked = _rest_day_hours(event, day)
    for each in takewhile(lambda e: e is not event, day.overtime):
        if each.event_date != event.event_date or each.kind not in COUNTED:
            continue
        if each.daily_hours_before is not None:
            worked = each.daily_hours_before
        if worked is not None:
            worked += each.hours
    if event.daily_hours_before is not None:
        worked = event.daily_hours_before
    if worked is None or worked + event.hours > _HOURS_IN_A_DAY:
        return None
    return worked


def follows_night_shift(
    event: OvertimeEvent, day: DayEvents, hours: Decimal | None
) -> bool:
    """Whether ``event`` is overtime added to a night shift of ``hours``.

    A night shift ends in the morning after its date: the overtime that
    continues it has either date.

    Returns:
        ``True`` with a night shift of exactly ``hours`` on the date of the
        event or on the day before, and for ``hours`` of ``None``; a total
        of several shifts is none.
    """
    if hours is None:
        return True
    return any(
        s.kind is ShiftKind.NIGHT and s.hours == hours for s in _shifts_of(event, day)
    )


def shift_known(event: OvertimeEvent, day: DayEvents) -> bool:
    """Whether the run states the shift ``event`` may be added to.

    Returns:
        ``True`` with a shift of stated kind and hours, at most a day's, on
        the date of the event or on the day before.
    """
    return any(
        s.kind is not None and s.hours is not None and s.hours <= _HOURS_IN_A_DAY
        for s in _shifts_of(event, day)
    )


def _shifts_of(event: OvertimeEvent, day: DayEvents) -> tuple[ShiftWorkEvent, ...]:
    dates = {event.event_date, event.event_date - timedelta(days=1)}
    return tuple(s for s in day.shifts if s.event_date in dates)


def _rest_day_hours(event: OvertimeEvent, day: DayEvents) -> Decimal | None:
    """Return the hours of holiday work on a rest day.

    Returns:
        Zero without holiday work; ``None`` for overtime not stated as work of
        the rest day, and when an event of holiday work does not state its
        hours or the date has two, which may be the same hours at two rates.
    """
    resting = event.kind is OvertimeKind.REST_DAY or (
        event.kind is OvertimeKind.NIGHT_HOLIDAY
        and day.rest_day is not None
        and day.rest_day.is_day_of(event.event_date)
    )
    if not resting:
        return None
    work = [e.hours for e in day.holiday_work if e.event_date == event.event_date]
    if not work:
        return Decimal(0)
    return work[0] if len(work) == 1 else None
