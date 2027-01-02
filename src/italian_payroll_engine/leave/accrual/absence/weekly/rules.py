"""Whole-day absences for a credit based on weeks actually worked."""

from __future__ import annotations

from calendar import monthrange
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SickLeaveEvent,
    SicknessEpisode,
    StudyPermitEvent,
    WageSupportEvent,
    WorkInjuryEvent,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date


def _span(first: date, last: date) -> tuple[date, ...]:
    """Expand a dated episode.

    Returns:
        Every date in the inclusive interval.
    """
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def _dated_days(event: object) -> tuple[date, ...]:
    """Read the dates reported by an insured absence.

    Returns:
        Days of events that report full days or contiguous calendar periods.
    """
    if isinstance(
        event,
        SicknessEpisode
        | MaternityLeaveEvent
        | ParentalLeaveEvent
        | ExtraordinaryLeaveEvent
        | MilitaryRecallEvent,
    ):
        return _span(event.started_on, event.ended_on)
    if isinstance(event, WorkInjuryEvent):
        return _span(event.injury_on, event.ended_on)
    if isinstance(event, SickLeaveEvent):
        return _span(
            event.event_date, event.event_date + timedelta(days=event.sick_days - 1)
        )
    if isinstance(
        event, DisabilityPermitEvent | PaternityLeaveEvent | GenderViolenceLeaveEvent
    ):
        return event.days
    return ()


def _taken_days(
    event: LeaveTakenEvent, hours: tuple[Decimal, ...], days_off: frozenset[date]
) -> set[date]:
    """Place the leave starting on its recorded date.

    Returns:
        Scheduled days taken in full, skipping rest days and holidays.
    """
    remaining, day = event.quantity, event.event_date
    whole: set[date] = set()
    while remaining > 0 and day < day.max:
        scheduled = hours[day.weekday()]
        if scheduled > 0 and day not in days_off:
            used = scheduled if event.bucket.unit == "hours" else 1
            if remaining >= used:
                whole.add(day)
            remaining -= used
        day += timedelta(days=1)
    return whole


def _absence_days(
    event: AbsenceEvent, hours: tuple[Decimal, ...], days_off: frozenset[date]
) -> set[date]:
    """Read ordinary absences, including those paid by the employer.

    Returns:
        Scheduled days covered in full by the event.
    """
    held = tuple(
        day for day in event.days if hours[day.weekday()] and day not in days_off
    )
    stated = event.working_days or 0
    if event.suspends_accrual or event.no_pay_due or stated >= len(held):
        return set(held)
    if event.hours >= sum(hours[day.weekday()] for day in held):
        return set(held)
    return set()


def _support_days(
    event: WageSupportEvent, hours: tuple[Decimal, ...], days_off: frozenset[date]
) -> set[date]:
    """Place an undated wage-support suspension only when it covers the month.

    Returns:
        The scheduled dates in the claim month, or none for partial support.
    """
    if event.hours != event.scheduled_hours:
        return set()
    first = event.event_date.replace(day=1)
    last = first.replace(day=monthrange(first.year, first.month)[1])
    return {
        day
        for day in _span(first, last)
        if hours[day.weekday()] and day not in days_off
    }


def whole_days(
    events: Iterable[object], hours: tuple[Decimal, ...], days_off: frozenset[date]
) -> frozenset[date]:
    """Exclude absences independently of whether the worker was paid.

    Returns:
        The dates of whole-day absences; partial-day leave leaves the day worked.
    """
    if not any(hours):
        return frozenset()
    whole: set[date] = set()
    taken_hours: defaultdict[date, Decimal] = defaultdict(Decimal)
    for event in events:
        if isinstance(event, LeaveTakenEvent):
            whole.update(_taken_days(event, hours, days_off))
        elif isinstance(event, AbsenceEvent):
            whole.update(_absence_days(event, hours, days_off))
        elif isinstance(event, WageSupportEvent):
            whole.update(_support_days(event, hours, days_off))
        else:
            whole.update(_dated_days(event))
            for day, used in _hourly_leave(event):
                taken_hours[day] += used
    return frozenset(
        whole
        | {day for day, used in taken_hours.items() if used >= hours[day.weekday()]}
    )


def _hourly_leave(event: object) -> tuple[tuple[date, Decimal], ...]:
    """Read permit hours stated against individual dates.

    Returns:
        Date and duration for each dated entry; empty for other events.
    """
    if isinstance(event, StudyPermitEvent):
        return ((event.event_date, event.hours),)
    if isinstance(
        event,
        DisabilityPermitEvent
        | GenderViolenceLeaveEvent
        | HourlyParentalLeaveEvent
        | NursingRestEvent,
    ):
        return tuple((part.day, part.hours) for part in event.hours)
    return ()
