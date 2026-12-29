"""The hours to pay of a month, from the week of the worker and its absences.

A day of the week of the worker has its hours (``WorkPattern.weekday_hours``),
or the week over its days: those stated, else five.  The free days end the week
with the weekly rest, the day before it too in a week of five
(:mod:`italian_payroll_engine.compensation.proration.rules`).  Off those hours go:

- a holiday, paid a share of the week instead, whatever weekday it falls on: L.
  260/1949 art. 5 c. 1 owes it to who is paid "in relazione alle ore di lavoro",
  "ragguagliandola a [...] un sesto dell'orario settimanale".  One on the weekly
  rest or in a sickness, an injury or a leave has its own clause;
- the days of a sickness, an injury or an insured leave, and the hours of those
  taken by the hour, whose handlers pay what is owed and deduct nothing;
- the unpaid absences, which deduct nothing either.

The TFR keeps the pay of the time a sickness, an injury or a maternity takes
away (art. 2120 c. 3 c.c.: "l'equivalente della retribuzione a cui il lavoratore
avrebbe avuto diritto in caso di normale svolgimento del rapporto di lavoro"),
and that of a permit, whose fixed pay a worker paid by the month keeps in it
too; not that of a parental or an extraordinary leave or of an unpaid absence.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.absence.month.room.rules import (
    HOURLY_SUSPENSIONS,
    UNPAID_LEAVES,
    suspended_days,
    whole_days,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.employment.fact.inputs import WorkPattern

__all__ = ["MonthTime", "WorkerWeek", "month_time", "worker_week"]

_ZERO = Decimal(0)
_WEEK = 7
_FIVE_DAYS = 5
_BY_THE_HOUR = (*HOURLY_SUSPENSIONS, DisabilityPermitEvent)


@dataclass(frozen=True)
class WorkerWeek:
    """The hours of each weekday of the worker, Monday 0.

    Attributes:
        hours: Hours by ``date.weekday()``, the days of work only.
        rest: ``date.weekday()`` of the weekly rest.
        stated: Whether the caller states the days.
    """

    hours: Mapping[int, Decimal]
    rest: int
    stated: bool

    @property
    def total(self) -> Decimal:
        """Hours of the week."""
        return sum(self.hours.values(), _ZERO)


@dataclass(frozen=True)
class MonthTime:
    """The time of a month to pay.

    Attributes:
        hours: Hours to pay, the holidays left out.
        holidays: Holidays paid a share of the week.
        kept: Hours of the time away whose pay the TFR keeps.
        kept_holidays: Holidays in that time paid by no clause of their own.
    """

    hours: Decimal
    holidays: int
    kept: Decimal = _ZERO
    kept_holidays: int = 0


def worker_week(
    pattern: WorkPattern | None, weekly: Decimal, days: int | None, rest: int
) -> WorkerWeek:
    """Return the week of the worker.

    Args:
        pattern: ``Employment.work_pattern``.
        weekly: Hours of the week.
        days: ``Employment.full_time_week_days``, five when not stated.
        rest: ``date.weekday()`` of the weekly rest.

    Returns:
        The hours the pattern states, else those of ``weekly`` even on the days
        that follow the rest.
    """
    stated = None if pattern is None else pattern.weekday_hours
    if stated is not None:
        return WorkerWeek({n: h for n, h in enumerate(stated) if h}, rest, stated=True)
    count = days or _FIVE_DAYS
    worked = sorted((rest + n) % _WEEK for n in range(1, count + 1))
    each = weekly / count
    return WorkerWeek(dict.fromkeys(worked, each), rest, stated=days is not None)


def _dates(span: tuple[date, date]) -> tuple[date, ...]:
    first, last = span
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def month_time(
    span: tuple[date, date],
    week: WorkerWeek,
    holidays: frozenset[date],
    events: Iterable[object],
) -> MonthTime:
    """Return the hours and the holidays to pay from ``span``.

    Args:
        span: First and last employed day of the month.
        week: The week of the worker.
        holidays: The holidays the CCNL pays.
        events: The events of the run.

    Returns:
        The hours of the days left, less those of the absences by the hour,
        never less than zero on a day; a holiday of a day held whole by an
        absence is not among the holidays paid.
    """
    events = tuple(events)
    held = [
        (event, suspended_days(event, span)) for event in events if not _paid(event)
    ]
    unpaid = [frozenset(whole_days(e)) for e in events if isinstance(e, AbsenceEvent)]
    away = frozenset().union(*(days for _, days in held), *unpaid)
    kept = frozenset().union(
        *(days for event, days in held if not isinstance(event, UNPAID_LEAVES))
    )
    sick = frozenset().union(
        *(days for event, days in held if isinstance(event, SicknessEpisode))
    )
    owed = {d for d in _dates(span) if d in holidays and d.weekday() != week.rest}
    worked = {
        day: week.hours[day.weekday()]
        for day in _dates(span)
        if day.weekday() in week.hours and day not in holidays
    }
    left = {day: hours for day, hours in worked.items() if day not in away}
    permits = _ZERO
    for event in events:
        if isinstance(event, _BY_THE_HOUR):
            taken = sum((_take(left, (i.day,), i.hours) for i in event.hours), _ZERO)
            parental = isinstance(event, HourlyParentalLeaveEvent)
            permits += _ZERO if parental else taken
        elif isinstance(event, AbsenceEvent) and not whole_days(event):
            _take(left, event.days, event.hours)
    return MonthTime(
        sum(left.values(), _ZERO),
        len(owed - away),
        permits + sum((h for day, h in worked.items() if day in kept), _ZERO),
        len(owed & (kept - sick)),
    )


def _paid(event: object) -> bool:
    """Return whether ``event`` is a leave the employer pays as the month.

    Returns:
        True for a marriage leave: its days stay among the hours to pay.
    """
    return (
        isinstance(event, DisabilityPermitEvent)
        and event.kind is InsuredPermitKind.MARRIAGE
    )


def _take(left: dict[date, Decimal], days: Iterable[date], hours: Decimal) -> Decimal:
    """Take ``hours`` off what is left of ``days``, the first before the others.

    Returns:
        The hours taken.
    """
    wanted = hours
    for day in days:
        taken = min(left.get(day, _ZERO), hours)
        if taken:
            left[day] -= taken
            hours -= taken
    return wanted - hours
