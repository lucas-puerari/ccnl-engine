"""The days of a parental or maternity leave an extra month does not accrue."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
)
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.monthly.rules import monthly_days
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
    from italian_payroll_engine.extra_month.parental.models import ParentalLeaveAccrual
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "KindDays",
    "kind_non_accruing",
    "own_days",
    "with_maternity",
    "with_recorded",
]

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


def with_maternity(
    days: KindDays, ccnl: CCNL | None, events: Iterable[WorkEvent]
) -> KindDays:
    """Return ``days`` with those of the compulsory leave an extra month loses.

    Farmacie art. 63: no 14th for the months of the leave, which accrue a
    fifth of the 13th (art. 62).

    Returns:
        The days by extra month, with each day of a
        :class:`MaternityLeaveEvent` for the extra months of
        ``MaternityRules.unaccrued_extra_months``.
    """
    rules = None if ccnl is None else ccnl.work_rules
    absence = None if rules is None else rules.insured_absence
    maternity = None if absence is None else absence.maternity
    if maternity is None or not maternity.unaccrued_extra_months:
        return days
    leave = frozenset(
        day
        for event in events
        if isinstance(event, MaternityLeaveEvent)
        for day in absence_days(event.started_on, event.ended_on)
    )
    lost = {
        kind: days.get(kind, frozenset()) | leave
        for kind in maternity.unaccrued_extra_months
    }
    return {**days, **lost}


def with_recorded(days: KindDays, windows: Iterable[ExtraMonthWindow]) -> KindDays:
    """Return ``days`` with those the windows of the months before record.

    Returns:
        The days of each extra month, of the run and of the earlier ones: a
        rule that sums the fractions of month needs them together.
    """
    merged = dict(days)
    for window in windows:
        before = merged.get(window.kind, frozenset())
        merged[window.kind] = before | frozenset(window.kind_non_accruing_days)
    return merged


def own_days(ctx: RunContext, extra: ExtraMonthSchedule) -> frozenset[date]:
    """Return the days of the run that accrue no rateo of ``extra`` alone.

    Returns:
        :func:`kind_non_accruing` and :func:`with_maternity` of the CCNL
        clauses and the run's events, for the extra month of ``extra``, and the
        days of a month that pays its own ratei.
    """
    clause = ctx.contract.ccnl.parameters.parental_leave_accrual
    events = ctx.request.events
    own = with_maternity(kind_non_accruing(clause, events), ctx.contract.ccnl, events)
    return own.get(extra.kind, frozenset()) | monthly_days(events)
