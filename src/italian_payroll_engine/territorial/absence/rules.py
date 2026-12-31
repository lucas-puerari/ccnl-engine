"""Days of absence a provincial allowance paid on the days worked loses.

CCRL Veneto panificazione pays the ERT "per le ore effettivamente lavorate"
(2022 art. 29, 2026 art. 32 A); by the maintainer decisions of 2026-12-06
the monthly amount loses 1/26 for each day of absence of the month that
the clause does not count as worked.  Ferie, sickness, an unpaid absence,
a parental, paternity or extraordinary leave and any other absence are
deducted.  The absences the clause counts as worked are not: an INAIL
injury, the first five months of a maternity leave (from the start the
event carries) and the L. 104/1992 permits; the assemblee, the cariche
sindacali and the terapie salvavita have no input and are never deducted.
The festività are not absences.

Each date counts once, whatever the events that name it: a whole day of
absence is one day, the hours of a permit (ROL, ex festività,
flessibilità, an unpaid absence of hours, hourly parental leave, nursing
rest) are the share of the worker's day they take, at most one day, and
nothing on a date already absent in full.  A date counted as worked is
never deducted, whatever else names it.  Whole days are Mondays to
Saturdays (the week of 26 days); ferie take their working days from the
day of the event.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

__all__ = ["MATERNITY_WORKED_MONTHS", "daily_hours", "deducted_days", "less_absences"]

#: Months from its start in which a maternity leave counts as worked.
MATERNITY_WORKED_MONTHS = 5
_SATURDAY = 5
_ONE = Decimal(1)
_WEEK_DAYS = 6
_MONTH_DAYS = 26


def _span(first: date, last: date) -> Iterator[date]:
    """Yield the Mondays to Saturdays from ``first`` to ``last``.

    Yields:
        Each day of the span but Sundays.
    """
    for offset in range((last - first).days + 1):
        day = first + timedelta(days=offset)
        if day.weekday() <= _SATURDAY:
            yield day


def _working_days(first: date, count: Decimal) -> Iterator[tuple[date, Decimal]]:
    """Yield ``count`` working days from ``first``, a fraction on the last.

    Yields:
        Each Monday to Saturday from ``first`` with its share of a day.
    """
    day, left = first, count
    while left > 0:
        if day.weekday() <= _SATURDAY:
            yield day, min(left, _ONE)
            left -= _ONE
        day += timedelta(days=1)


def _add_months(day: date, months: int) -> date:
    index = day.month - 1 + months
    year, month = day.year + index // 12, index % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


@dataclass
class _Month:
    """The dates of one month: absent in full, absent in part, worked."""

    whole: set[date] = field(default_factory=set)
    share: dict[date, Decimal] = field(default_factory=dict)
    worked: set[date] = field(default_factory=set)

    def add_share(self, day: date, days: Decimal) -> None:
        self.share[day] = self.share.get(day, Decimal(0)) + days

    def total(self, first: date, last: date) -> Decimal:
        """Return the days absent from ``first`` to ``last``, each date once.

        Returns:
            One per date absent in full, the share of the others up to one;
            nothing for a date counted as worked.
        """
        days = sum(
            (_ONE for d in self.whole - self.worked if first <= d <= last), Decimal(0)
        )
        return days + sum(
            (
                min(share, _ONE)
                for d, share in self.share.items()
                if first <= d <= last and d not in self.whole and d not in self.worked
            ),
            Decimal(0),
        )


def _worked(event: object) -> Iterable[date]:
    """Return the dates ``event`` counts as worked.

    Returns:
        The days of an INAIL injury, of a L. 104 permit and of the first
        five months of a maternity leave; none for another event.
    """
    if isinstance(event, WorkInjuryEvent):
        return _span(event.injury_on, event.ended_on)
    if isinstance(event, DisabilityPermitEvent) and _is_disability(event):
        return (*event.days, *(h.day for h in event.hours))
    if isinstance(event, MaternityLeaveEvent):
        start = _add_months(event.started_on, MATERNITY_WORKED_MONTHS)
        return _span(event.started_on, start - timedelta(days=1))
    return ()


def _is_disability(event: DisabilityPermitEvent) -> bool:
    return event.kind is InsuredPermitKind.DISABILITY


def _whole(event: object) -> Iterable[date]:
    """Return the dates ``event`` is absent in full.

    Returns:
        The days of a sickness, a parental, extraordinary, paternity or
        gender-violence leave taken whole, a recall to arms, an unpaid
        absence of days and a maternity leave after its first five months;
        none for another event.
    """
    if isinstance(
        event,
        (
            SicknessEpisode,
            ParentalLeaveEvent,
            ExtraordinaryLeaveEvent,
            MilitaryRecallEvent,
        ),
    ):
        return _span(event.started_on, event.ended_on)
    if isinstance(event, MaternityLeaveEvent):
        start = _add_months(event.started_on, MATERNITY_WORKED_MONTHS)
        return _span(start, event.ended_on)
    if isinstance(event, SickLeaveEvent):
        return (d for d, _ in _working_days(event.event_date, Decimal(event.sick_days)))
    if isinstance(event, AbsenceEvent) and not _in_hours(event):
        return _span(event.event_date, event.end_date or event.event_date)
    if isinstance(event, PaternityLeaveEvent | GenderViolenceLeaveEvent) or (
        isinstance(event, DisabilityPermitEvent) and not _is_disability(event)
    ):
        return event.days
    return ()


def _in_hours(event: AbsenceEvent) -> bool:
    return event.end_date is None and event.working_days is None


def _hours(event: object) -> Iterable[tuple[date, Decimal]]:
    """Return the hours of a permit by date.

    Returns:
        The hours of a permit of ROL, ex festività or flessibilità, of an
        unpaid absence of hours, of an hourly parental leave or a nursing
        rest; none for another event.
    """
    if isinstance(event, LeaveTakenEvent) and event.bucket is not LeaveBucket.FERIE:
        return ((event.event_date, event.quantity),)
    if isinstance(event, AbsenceEvent) and _in_hours(event):
        return ((event.event_date, event.hours),)
    if isinstance(event, (HourlyParentalLeaveEvent, NursingRestEvent)) or (
        isinstance(event, DisabilityPermitEvent) and not _is_disability(event)
    ):
        return ((h.day, h.hours) for h in event.hours)
    return ()


def _record(event: object, month: _Month, daily_hours: Decimal | None) -> None:
    """Record the dates ``event`` deducts, or counts as worked, in ``month``."""
    month.worked.update(_worked(event))
    month.whole.update(_whole(event))
    if isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE:
        for day, days in _working_days(event.event_date, event.quantity):
            month.add_share(day, days)
    for day, hours in _hours(event):
        if daily_hours is None:
            month.whole.add(day)
        else:
            month.add_share(day, hours / daily_hours)


def daily_hours(
    weekly_hours: Decimal | None, hourly_divisor: Decimal | None
) -> Decimal | None:
    """Return the hours of the worker's day on the week of six days.

    Args:
        weekly_hours: The worker's weekly hours (the part time when stated,
            else the full time), ``None`` when neither is stated.
        hourly_divisor: Hourly divisor of the CCNL on the day.

    Returns:
        The weekly hours over six; without them the hours of a day of the
        26 the divisor spreads over the month (173 / 26 for panificazione);
        ``None`` when neither is known.
    """
    if weekly_hours is not None:
        return weekly_hours / _WEEK_DAYS
    if hourly_divisor is not None:
        return hourly_divisor / _MONTH_DAYS
    return None


def deducted_days(
    events: Iterable[object], day: date, daily_hours: Decimal | None = None
) -> Decimal:
    """Return the days of absence of the month of ``day`` not counted as worked.

    Args:
        events: Events of the run.
        day: A day of the competence month.
        daily_hours: Hours of the worker's day on the week of six days;
            ``None`` counts a permit in hours as a whole day.

    Returns:
        The days, each date of the month once.
    """
    month = _Month()
    for event in events:
        _record(event, month, daily_hours)
    last = calendar.monthrange(day.year, day.month)[1]
    return month.total(day.replace(day=1), day.replace(day=last))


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
