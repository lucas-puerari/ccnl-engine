"""Whether a month is wholly in a leave that suspends a contractual fund.

The regulation of Fondo Est (art. 3) frees the employer "nei periodi di
aspettativa non retribuita".  Its circular 2/2010 lists them: the leaves
without pay (public or union office, family reasons, training, addiction), the
parental leave, which INPS may indemnify, and the unpaid leave for sickness,
which follows the comporto.  The kind of leave decides, not the pay: a
disciplinary suspension, a strike and a sickness within the comporto are none
of them, and the compulsory maternity leave has the contribution due (FAQ of
the fund).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import DISCIPLINARY_SUSPENSION, AbsenceEvent
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.month.rules import month_method, payable
from ccnl_engine.sickness.day.rules import SickDayKind
from ccnl_engine.sickness.models import SicknessEpisode, SicknessHistory
from ccnl_engine.sickness.pay.handlers import episode_pay
from ccnl_engine.sickness.services import sickness_terms

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.sickness.term.rules import SicknessTerms

__all__ = ["UNPAID_KINDS", "in_unpaid_leave"]

#: Events that may leave a whole month without pay.
UNPAID_KINDS = (AbsenceEvent, SicknessEpisode, ParentalLeaveEvent)


def _days(first: date, last: date) -> frozenset[date]:
    return frozenset(
        first + timedelta(days=step) for step in range((last - first).days + 1)
    )


def _with_earlier(
    terms: SicknessTerms, event: WorkEvent, events: tuple[WorkEvent, ...]
) -> SicknessTerms:
    """Return ``terms`` with the episodes of the run ``event`` can continue.

    Returns:
        The terms, the earlier episodes of ``events`` in their history, as
        when the run pays them in order.
    """
    history = terms.history
    for other in events:
        if isinstance(other, SicknessEpisode) and other.event_date < event.event_date:
            history = SicknessHistory(history.with_episode(other))
    return replace(terms, history=history)


def _leave_days(
    event: WorkEvent, employed: tuple[date, date], terms: SicknessTerms
) -> frozenset[date]:
    """Return the days of the month ``event`` holds in an unpaid leave.

    Returns:
        The days of an absence no pay is due for, unless a sanction, of a
        parental leave, and of a sickness past the comporto on all its days
        of the month; none otherwise.
    """
    if isinstance(event, AbsenceEvent):
        leave = event.no_pay_due is True and event.reason != DISCIPLINARY_SUSPENSION
        return frozenset(event.days) if leave else frozenset()
    if not isinstance(event, (ParentalLeaveEvent, SicknessEpisode)):
        return frozenset()
    span = event.within(*employed)
    if span is None:
        return frozenset()
    if isinstance(event, ParentalLeaveEvent):
        return _days(*span)
    pay = episode_pay(event, span, terms)
    segments = () if pay is None else pay.segments
    past = bool(segments) and all(
        s.kind is SickDayKind.BEYOND_COMPORTO for s in segments
    )
    return _days(*span) if past else frozenset()


def in_unpaid_leave(ctx: RunContext, *, without_pay: bool) -> bool:
    """Whether the regular month of ``ctx`` is wholly in an unpaid leave.

    Returns:
        True when the leaves hold every employed day of the month, or every
        day its events cover in a month ``without_pay`` whose other days are
        not working days.  A day worked keeps the contribution due, also when
        a clause of one quota for each day of absence leaves it no pay.
    """
    terms = sickness_terms(ctx)
    if terms.employed is None:
        return False
    month = _days(*terms.employed)
    found = [e for e in ctx.request.events if isinstance(e, UNPAID_KINDS)]
    held = [
        _leave_days(e, terms.employed, _with_earlier(terms, e, ctx.request.events))
        & month
        for e in found
    ]
    left = month - frozenset().union(*held)
    if not left:
        return True
    if not (without_pay and all(held)):
        return False
    method = None if terms.quota is None else terms.quota.method
    week = ctx.request.full_time_week_days
    return not payable(left, month_method(method, week), None)
