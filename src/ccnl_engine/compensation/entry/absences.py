"""Days not of effective service, for an entry level counted in them.

The engine sees the days of the runs it computes:

- the sickness episodes of the opening state, those an import states
  (``OpeningBalances.sickness_episodes``) included, and of the run;
- the other absences an import states (``OpeningBalances.entry_absence_days``)
  or the runs closed while the worker was paid the entry level recorded
  (``EmploymentAccrualState.entry_absence_days``), and those of the run.

An absence before the first run the engine computed that the import does
not state is not known: the months count from the hire date as if it had
not been taken.  A new employment opens with the zero state: nothing is
missing.

A day is not effective service when it is a calendar day of a sickness
episode, a maternity, parental, paternity or extraordinary leave, a work
injury, or an unpaid absence of whole days (one stating its
``working_days``, suspending the accrual or owing no pay).  An absence of
hours, the ferie, the permits and the rests are effective service; a
:class:`~ccnl_engine.event.facade.SickLeaveEvent` amount states no day and
needs its :class:`~ccnl_engine.event.facade.SicknessEpisode`.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.event.facade import (
    AbsenceEvent,
    ExtraordinaryLeaveEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.balance.competence.models import EmploymentAccrualState
    from ccnl_engine.compensation.models import Level
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["entry_absence_days", "entry_absences", "known_absences", "run_absences"]

_SPANS = (
    SicknessEpisode,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ExtraordinaryLeaveEvent,
)


def _span(first: date, last: date) -> tuple[date, ...]:
    """Return the calendar days from ``first`` to ``last``, both included.

    Returns:
        The days in order, empty when ``last`` is before ``first``.
    """
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def _days(event: object) -> tuple[date, ...]:
    """Return the days of ``event`` that are not effective service.

    Returns:
        Its calendar days, or none for an event of effective service.
    """
    if isinstance(event, _SPANS):
        return _span(event.started_on, event.ended_on)
    if isinstance(event, WorkInjuryEvent):
        return _span(event.injury_on, event.ended_on)
    if isinstance(event, PaternityLeaveEvent):
        return event.days
    if isinstance(event, AbsenceEvent) and (
        event.working_days is not None or event.suspends_accrual or event.no_pay_due
    ):
        return event.days
    return ()


def run_absences(events: Iterable[object]) -> frozenset[date]:
    """Return the days of the events of a run that are not effective service.

    Returns:
        The union of their days.
    """
    return frozenset(day for event in events for day in _days(event))


def _state_absences(state: EmploymentAccrualState) -> frozenset[date]:
    """Return the days of the state that were not effective service.

    Returns:
        The recorded entry absences and the days of its sickness episodes.
    """
    return frozenset(state.entry_absence_days) | run_absences(state.sickness_episodes)


def known_absences(request: PeriodCalculationRequest, level: Level) -> frozenset[date]:
    """Return every day not of effective service the run knows.

    Returns:
        The days of the opening state and of the run for a level counted in
        months of effective service; none for any other level.
    """
    if level.transition_service_months is None:
        return frozenset()
    return _state_absences(request.opening_state.accrual) | run_absences(request.events)


def entry_absence_days(
    request: PeriodCalculationRequest, selected: Level, paid: Level
) -> tuple[date, ...] | None:
    """Return the entry absences the closing state records.

    Args:
        request: The request of the run.
        selected: The level the request states.
        paid: The level the run paid after its transition.

    Returns:
        The recorded days with those of the run's events, in day order,
        while the run pays a level counted in months of effective service;
        ``None`` to keep the state's.
    """
    if selected.transition_service_months is None or paid.code != selected.code:
        return None
    accrual = request.opening_state.accrual
    days = frozenset(accrual.entry_absence_days) | run_absences(request.events)
    return tuple(sorted(days))


def entry_absences(ctx: RunContext) -> tuple[date, ...] | None:
    """Return the entry absences the closing state of the run records.

    Returns:
        :func:`entry_absence_days` of the level the request states and the
        level the run paid.
    """
    selected = ctx.contract.ccnl.level_by_code(ctx.request.level_code)
    return entry_absence_days(ctx.request, selected, ctx.contract.level)
