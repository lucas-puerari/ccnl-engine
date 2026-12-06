"""Time not of effective service, for an entry level counted in it.

The engine sees the time of the runs it computes:

- the sickness episodes of the opening state, those an import states
  (``OpeningBalances.sickness_episodes``) included, and of the run;
- the other absences an import states (``OpeningBalances.entry_absence_days``)
  or the runs closed while the worker was paid the entry level recorded
  (``EmploymentAccrualState.entry_absence_days`` and ``entry_absence_hours``),
  and those of the run.

An absence before the first run the engine computed that the import does
not state is not known: the months count from the hire date as if it had
not been taken.  A new employment opens with the zero state: nothing is
missing.

Not effective service: the calendar days of a sickness episode and of an
extraordinary leave of art. 42 c. 5 D.Lgs. 151/2001 (c. 5-quinquies refers
to art. 4 c. 2 L. 53/2000: "Il congedo non è computato nell'anzianità di
servizio"), the days of an unpaid absence of whole days (one stating its
``working_days``, suspending the accrual or owing no pay) and the hours of
any other unpaid absence.  Effective service, by law or by the CCNL:
maternity (art. 22 c. 3 D.Lgs. 151/2001; Portieri art. 95 c. 2), paternity
(art. 29 c. 1, which applies art. 22), parental leave (art. 34 c. 5), work
injury (art. 2110 c. 3 c.c.), the ferie, the permits and the rests.  A
:class:`~ccnl_engine.event.facade.SickLeaveEvent` amount states no day and
needs its :class:`~ccnl_engine.event.facade.SicknessEpisode`.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.entry.service import Absences
from ccnl_engine.event.facade import (
    AbsenceEvent,
    ExtraordinaryLeaveEvent,
    SicknessEpisode,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.balance.competence.models import EmploymentAccrualState
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "daily_hours",
    "entry_absence_days",
    "entry_absences",
    "known_absences",
    "run_absences",
]

type Hours = tuple[tuple[date, Decimal], ...]

_WEEK_DAYS = 5
_WEEKS_PER_MONTH = Decimal(52) / Decimal(12)


def _span(first: date, last: date) -> tuple[date, ...]:
    """Return the calendar days from ``first`` to ``last``, both included.

    Returns:
        The days in order, empty when ``last`` is before ``first``.
    """
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def _days(event: object) -> tuple[date, ...]:
    """Return the whole days of ``event`` that are not effective service.

    Returns:
        Its calendar days, or none for an event of effective service or
        of hours.
    """
    if isinstance(event, SicknessEpisode | ExtraordinaryLeaveEvent):
        return _span(event.started_on, event.ended_on)
    if isinstance(event, AbsenceEvent) and (
        event.working_days is not None or event.suspends_accrual or event.no_pay_due
    ):
        return event.days
    return ()


def _hours(events: Iterable[object]) -> Hours:
    """Return the hours of the unpaid absences of hours, summed by day.

    Returns:
        ``(day, hours)`` pairs in day order.
    """
    by_day: defaultdict[date, Decimal] = defaultdict(Decimal)
    for event in events:
        if isinstance(event, AbsenceEvent) and not _days(event):
            by_day[event.event_date] += event.hours
    return tuple(sorted(by_day.items()))


def run_absences(events: Iterable[object]) -> frozenset[date]:
    """Return the whole days of the events of a run not of effective service.

    Returns:
        The union of their days.
    """
    return frozenset(day for event in events for day in _days(event))


def daily_hours(request: PeriodCalculationRequest, ccnl: CCNL, level: Level) -> Decimal:
    """Return the hours of a working day of the worker.

    Returns:
        The stated weekly hours, else the full-time ones, else those of the
        hourly divisor of the level (173 a month: 40 a week), over the
        stated days of the week, else five (Portieri art. 62 c. 1: five or
        six; five counts fewer absent days).
    """
    stated = request.weekly_hours or request.full_time_weekly_hours
    if stated is not None:
        weekly = stated.value
    else:
        divisor = level.hourly_divisor or ccnl.parameters.hourly_divisor
        period = request.period_id
        monthly = divisor.value_at(date(period.year, period.month, 1))
        weekly = (monthly / _WEEKS_PER_MONTH).quantize(Decimal(1), ROUND_HALF_UP)
    return weekly / (request.full_time_week_days or _WEEK_DAYS)


def _merged(*parts: Hours) -> Hours:
    """Return the hours of ``parts`` summed by day, in day order.

    Returns:
        ``(day, hours)`` pairs.
    """
    by_day: defaultdict[date, Decimal] = defaultdict(Decimal)
    for part in parts:
        for day, hours in part:
            by_day[day] += hours
    return tuple(sorted(by_day.items()))


def _state(state: EmploymentAccrualState) -> frozenset[date]:
    """Return the whole days of the state that were not effective service.

    Returns:
        The recorded entry absences and the days of its sickness episodes.
    """
    return frozenset(state.entry_absence_days) | run_absences(state.sickness_episodes)


def known_absences(
    request: PeriodCalculationRequest, ccnl: CCNL, level: Level
) -> Absences:
    """Return the time not of effective service the run knows.

    Returns:
        The days and hours of the opening state and of the run for a level
        counted in months of effective service; nothing for another level.
    """
    if level.transition_service_months is None:
        return Absences()
    accrual = request.opening_state.accrual
    return Absences(
        days=_state(accrual) | run_absences(request.events),
        hours=_merged(accrual.entry_absence_hours, _hours(request.events)),
        daily_hours=daily_hours(request, ccnl, level),
    )


def entry_absence_days(
    request: PeriodCalculationRequest, selected: Level, paid: Level
) -> tuple[tuple[date, ...], Hours] | None:
    """Return the entry absences the closing state records.

    Args:
        request: The request of the run.
        selected: The level the request states.
        paid: The level the run paid after its transition.

    Returns:
        The recorded days and hours with those of the run's events, in day
        order, while the run pays a level counted in months of effective
        service; ``None`` to keep the state's.
    """
    if selected.transition_service_months is None or paid.code != selected.code:
        return None
    accrual = request.opening_state.accrual
    days = frozenset(accrual.entry_absence_days) | run_absences(request.events)
    hours = _merged(accrual.entry_absence_hours, _hours(request.events))
    return tuple(sorted(days)), hours


def entry_absences(ctx: RunContext) -> tuple[tuple[date, ...], Hours] | None:
    """Return the entry absences the closing state of the run records.

    Returns:
        :func:`entry_absence_days` of the level the request states and the
        level the run paid.
    """
    selected = ctx.contract.ccnl.level_by_code(ctx.request.level_code)
    return entry_absence_days(ctx.request, selected, ctx.contract.level)
