"""Days of absence a provincial allowance paid on the days worked loses.

CCRL Veneto panificazione pays the ERT "per le ore effettivamente lavorate"
(2022 art. 29, 2026 art. 32 A); by the maintainer decision of 2026-12-06
the monthly amount loses 1/26 for each day of absence of the month that
the clause does not count as worked.  Ferie, sickness, an unpaid absence,
a parental, paternity or extraordinary leave and any other absence are
deducted.  The absences the clause counts as worked are not: an INAIL
injury, the first five months of a maternity leave (from the start the
event carries) and the L. 104/1992 permits; the assemblee, the cariche
sindacali and the terapie salvavita have no input and are never deducted.
The festività are not absences.

Days are Mondays to Saturdays (the week of 26 days).  A day of ferie is
one working day of the event; a permit taken in hours (ROL, ex
festività, flessibilità, hourly parental leave, nursing rest) counts one
day per day it falls on: the engine has no conversion of those hours to
days.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.inputs import MaternityLeaveEvent, PaternityLeaveEvent
from ccnl_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["MATERNITY_WORKED_MONTHS", "deducted_days", "less_absences"]

#: Months from its start in which a maternity leave counts as worked.
MATERNITY_WORKED_MONTHS = 5
_SATURDAY = 5


def _month(day: date) -> tuple[date, date]:
    last = calendar.monthrange(day.year, day.month)[1]
    return day.replace(day=1), day.replace(day=last)


def _days(first: date, last: date, month: tuple[date, date]) -> int:
    """Return the Mondays to Saturdays of ``first``-``last`` in ``month``.

    Returns:
        The days, zero when the span is outside the month.
    """
    start, end = max(first, month[0]), min(last, month[1])
    span = (end - start).days + 1
    return sum(
        1 for i in range(span) if (start + timedelta(days=i)).weekday() <= _SATURDAY
    )


def _add_months(day: date, months: int) -> date:
    index = day.month - 1 + months
    year, month = day.year + index // 12, index % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def _dates(days: Iterable[date], month: tuple[date, date]) -> int:
    return len({d for d in days if month[0] <= d <= month[1]})


def _span(event: object) -> tuple[date, date] | None:
    """Return the span of a leave counted by its days, ``None`` for others.

    Returns:
        The days deducted: all of a sickness, a parental or extraordinary
        leave or an unpaid absence, those of a maternity leave after its
        first five months.
    """
    if isinstance(
        event, (SicknessEpisode, ParentalLeaveEvent, ExtraordinaryLeaveEvent)
    ):
        return event.started_on, event.ended_on
    if isinstance(event, MaternityLeaveEvent):
        start = _add_months(event.started_on, MATERNITY_WORKED_MONTHS)
        return start, event.ended_on
    if isinstance(event, AbsenceEvent):
        return event.event_date, event.end_date or event.event_date
    return None


def _dated(event: object) -> tuple[date, ...]:
    """Return the days a permit in hours or a paternity leave falls on.

    Returns:
        The days, empty for another event.
    """
    if isinstance(event, PaternityLeaveEvent):
        return event.days
    if isinstance(event, (HourlyParentalLeaveEvent, NursingRestEvent)):
        return tuple(h.day for h in event.hours)
    return ()


def _counted(event: object, month: tuple[date, date]) -> Decimal | None:
    """Return the days of a leave stated as a count on one date.

    Returns:
        The working days of ferie, one day of a permit in hours, the sick
        days of a sick leave; ``None`` for another event.
    """
    if isinstance(event, LeaveTakenEvent):
        inside = month[0] <= event.event_date <= month[1]
        days = event.quantity if event.bucket is LeaveBucket.FERIE else Decimal(1)
        return days if inside else Decimal(0)
    if isinstance(event, SickLeaveEvent):
        inside = month[0] <= event.event_date <= month[1]
        return Decimal(event.sick_days) if inside else Decimal(0)
    return None


def _event_days(event: object, month: tuple[date, date]) -> Decimal:
    """Return the days of ``event`` the allowance loses in ``month``.

    Returns:
        The days; zero for an event of time worked or counted as worked.
    """
    counted = _counted(event, month)
    if counted is not None:
        return counted
    span = _span(event)
    if span is not None:
        return Decimal(_days(*span, month))
    return Decimal(_dates(_dated(event), month))


def deducted_days(events: Iterable[object], day: date) -> Decimal:
    """Return the days of absence of the month of ``day`` not counted as worked.

    Returns:
        The sum over the events of the run, in days of the 26-day week.
    """
    month = _month(day)
    return sum((_event_days(event, month) for event in events), Decimal(0))


def less_absences(
    divisor: int | None, series: TimeSeries, absent_days: Decimal
) -> TimeSeries:
    """Return ``series`` less 1/``divisor`` per day of absence, at least zero.

    Returns:
        ``series`` unchanged without a divisor or a day of absence, else
        each value times ``(divisor - absent_days) / divisor``, floored at
        zero and rounded to the cent.
    """
    if divisor is None or not absent_days:
        return series
    share = max(Decimal(0), divisor - absent_days) / divisor
    return TimeSeries(
        periods=tuple(
            p
            if p.value is None
            else p.model_copy(update={"value": money(p.value * share)})
            for p in series.periods
        )
    )
