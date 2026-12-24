"""The parental-leave days an extra month does not accrue, by extra month."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.event.facade import ParentalLeaveEvent
from ccnl_engine.extra_month.days import absence_days
from ccnl_engine.extra_month.monthly.rules import monthly_days
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.extra_month.parental.models import ParentalLeaveAccrual
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["KindDays", "kind_non_accruing", "own_days", "settled_kind_days"]

#: Days that accrue no rateo of one extra month only, by extra month.
type KindDays = Mapping[ExtraMonthKind, frozenset[date]]


def kind_non_accruing(
    clause: ParentalLeaveAccrual | None, events: Iterable[WorkEvent]
) -> KindDays:
    """Return the parental-leave days each extra month of ``clause`` loses.

    A day of a :class:`ParentalLeaveEvent` before ``clause.accrues_from``
    accrues no rateo of the extra months of ``clause.kinds``.  An hourly
    parental leave is not one: the day it falls on is a day worked.

    Returns:
        The days by extra month; empty without the clause or such a day.
    """
    if clause is None:
        return {}
    days = frozenset(
        day
        for event in events
        if isinstance(event, ParentalLeaveEvent)
        for day in absence_days(event.started_on, event.ended_on)
        if day < clause.accrues_from
    )
    if not days:
        return {}
    return dict.fromkeys(clause.kinds, days)


def own_days(ctx: RunContext, extra: ExtraMonthSchedule) -> frozenset[date]:
    """Return the days of the run that accrue no rateo of ``extra`` alone.

    Returns:
        :func:`kind_non_accruing` of the CCNL clause and the run's events,
        for the extra month of ``extra``, and the days of a month that pays its
        own ratei.
    """
    clause = ctx.contract.ccnl.parameters.parental_leave_accrual
    events = ctx.request.events
    own = kind_non_accruing(clause, events).get(extra.kind, frozenset())
    return own | monthly_days(events)


def settled_kind_days(request: PeriodCalculationRequest, ccnl: CCNL) -> KindDays:
    """Return the days that accrue no rateo of one extra month at the end.

    The month the employment ends in pays all its ratei there: a consent to
    the monthly payment takes out only the months before it, which the opening
    state keeps.

    Returns:
        :func:`kind_non_accruing` of the run's events, with the days the state
        keeps for a CCNL that lets the months pay their ratei.
    """
    parental = ccnl.parameters.parental_leave_accrual
    own = kind_non_accruing(parental, request.events)
    work = ccnl.work_rules
    if work is None or work.monthly_extra_months is None:
        return own
    windows = request.opening_state.accrual.extra_month_windows
    return {
        kind: own.get(kind, frozenset()).union(
            *(w.kind_non_accruing_days for w in windows if w.kind is kind)
        )
        for kind in ExtraMonthKind
    }
