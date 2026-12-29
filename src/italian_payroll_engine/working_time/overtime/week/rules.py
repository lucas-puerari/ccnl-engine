"""Position of an event among the extra hours of its week.

Autoscuole art. 42: the 18% on the part-time supplementary hours "si applica
dalla seconda ora settimanale di lavoro supplementare".  A weekly threshold
of a band of supplementary hours counts those hours, not every hour worked.
The overtime of a band that counts it alone (``OvertimeBand.weekly_count``) is
counted the same way: Chimica-farmaceutica art. 9 F, continuous cycle, "10% per le
prime 4 ore settimanali" added to the programme.  They come from the events of the
run of the same kind, supplementary or overtime:

- the week runs from Monday to Sunday and holds the events by their date, in
  the order of the dates and, on one date, in that of the run;
- a week with more supplementary hours than the contract leaves up to the full
  time, or an event of more than 24 hours, is not one week but a total put on a
  date: its events have no position;
- a week that starts in the month before may hold hours an earlier run paid:
  ``OvertimeEvent.weekly_supplementary_hours_before`` states them, and places
  the later events of its week too.  Without it the run counts its own events
  and says so (:func:`earlier_hours_unknown`).
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from itertools import takewhile
from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from italian_payroll_engine.working_time.overtime.day.rules import COUNTED

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.overtime.day.rules import DayEvents

__all__ = ["earlier_hours_unknown", "extra_hours_before"]

_SUPPLEMENTARY = frozenset({
    OvertimeKind.SUPPLEMENTARY,
    OvertimeKind.SUPPLEMENTARY_NIGHT,
})

_HOURS_IN_A_DAY = Decimal(24)


def _monday(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _week_of(event: OvertimeEvent, day: DayEvents) -> list[OvertimeEvent]:
    """Return the events of the week of ``event`` counted with it, by date.

    Returns:
        The events of the run, those of one date in the order it lists them.
    """
    monday = _monday(event.event_date)
    kinds = _SUPPLEMENTARY if event.kind in _SUPPLEMENTARY else COUNTED
    return sorted(
        (
            e
            for e in day.overtime
            if e.kind in kinds and _monday(e.event_date) == monday
        ),
        key=lambda e: e.event_date,
    )


def extra_hours_before(event: OvertimeEvent, day: DayEvents) -> Decimal | None:
    """Return the extra hours of the week worked before ``event``.

    Args:
        event: One of ``day.overtime``, the same object.
        day: The work of the run.

    Returns:
        The hours last stated in the week, zero without any, and those of the
        events since; ``None`` when the hours are more than a week holds.
    """
    limit = day.supplementary_week if event.kind in _SUPPLEMENTARY else None
    before = found = Decimal(0)
    for each in _week_of(event, day):
        if each.weekly_supplementary_hours_before is not None:
            before = each.weekly_supplementary_hours_before
        if each is event:
            found = before
        before += each.hours
        if limit is None and each.hours > _HOURS_IN_A_DAY:
            return None
    if limit is not None and before > limit:
        return None
    return found


def earlier_hours_unknown(event: OvertimeEvent, day: DayEvents) -> bool:
    """Whether an earlier run may hold extra hours of the week.

    Returns:
        ``True`` when the week starts in the month before the one of
        ``event``, and neither ``event`` nor an earlier event of the week
        states the hours before it or has a date of that month.
    """
    monday = _monday(event.event_date)
    if monday.month == event.event_date.month:
        return False
    earlier = takewhile(lambda e: e is not event, _week_of(event, day))
    return not any(
        e.weekly_supplementary_hours_before is not None
        or e.event_date.month == monday.month
        for e in (*earlier, event)
    )
