"""Hours of the year before an overtime event, counted by the engine.

A few CCNLs change the pay, or give a notice, past a number of hours of the
calendar year: 13% on the first 75 hours of weekday overtime, then 20% and 33%
(Igiene ambientale art. 19 c. 3); a higher rate on the supplementary hours past
a share of the annual ones; the yearly limits.  The state keeps the hours of
the months closed in the year, and the count of an event is theirs plus the
hours of the events before it in the run.

A count the caller states wins, and the next events of the run go on from it.
Without it, the count is known only when every month of the year since the hire
is closed: January, or the month of the hire, starts from zero.  Not counted:
the hours of a multi-week programme, whose period is not the calendar year, and
those under the 'quote esenti', which the caller names.
"""

from __future__ import annotations

from dataclasses import fields, replace
from datetime import date
from decimal import Decimal
from operator import itemgetter
from typing import TYPE_CHECKING, Any

from ccnl_engine.balance.competence.month.models import ExtraHours
from ccnl_engine.event.facade import OvertimeEvent
from ccnl_engine.working_time.event_kinds import OvertimeKind
from ccnl_engine.working_time.overtime.limit.rules import ELASTIC_KINDS, OVERTIME_KINDS

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.agreement.models import CCNL
    from ccnl_engine.balance.competence.month.models import ClosedMonth
    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["closed_hours", "counts_the_year", "event_hours", "with_year_hours"]

_ZERO = Decimal(0)
_SUPPLEMENTARY = frozenset({
    OvertimeKind.SUPPLEMENTARY,
    OvertimeKind.SUPPLEMENTARY_NIGHT,
})
#: The kinds paid as weekday overtime where the CCNL has no band for them.
_WEEKDAY = frozenset({
    OvertimeKind.WEEKDAY,
    OvertimeKind.SATURDAY,
    OvertimeKind.SUNDAY,
})
#: Field of :class:`ExtraHours` a kind adds to, and the event fields that count it.
_COUNTS = (
    (_WEEKDAY, "weekday", ("yearly_overtime_hours_before",)),
    (OVERTIME_KINDS, "overtime", ("annual_overtime_hours_before",)),
    (
        _SUPPLEMENTARY,
        "supplementary",
        ("yearly_overtime_hours_before", "supplementary_hours_before"),
    ),
    (ELASTIC_KINDS, "elastic", ("yearly_overtime_hours_before",)),
)


def counts_the_year(ccnl: CCNL) -> bool:
    """Return whether a rule of ``ccnl`` counts the hours of the year.

    Returns:
        True for a band past yearly hours, a rate past a share of the annual
        part-time hours or a yearly limit.
    """
    work = ccnl.work_rules
    rules = None if work is None else work.time_supplements
    if rules is None:
        return False
    return (
        rules.supplementary_excess is not None
        or rules.annual_limits is not None
        or any(b.hour_threshold_per_year is not None for b in rules.overtime_bands)
    )


def event_hours(events: Iterable[WorkEvent], year: int) -> ExtraHours:
    """Return the hours of the overtime events worked in ``year``.

    Returns:
        Their totals, banked hours included.
    """
    totals = dict.fromkeys((name for _, name, _ in _COUNTS), _ZERO)
    for event in events:
        if isinstance(event, OvertimeEvent) and event.event_date.year == year:
            for kinds, name, _ in _COUNTS:
                totals[name] += event.hours if event.kind in kinds else _ZERO
    return ExtraHours(**totals)


def closed_hours(request: PeriodCalculationRequest) -> ExtraHours | None:
    """Return the hours of the year in the months before the run.

    Returns:
        Their totals; ``None`` when a month since January or the hire is not
        closed here.
    """
    period, hired = request.period_id, request.employment_period
    first = 1
    if hired is not None and hired.started_on.year == period.year:
        first = hired.started_on.month
    kept: dict[date, ClosedMonth] = {
        m.month: m
        for m in request.opening_state.accrual.closed_months
        if m.month.year == period.year and m.extra_hours is not None
    }
    needed = {date(period.year, month, 1) for month in range(first, period.month)}
    if not needed <= kept.keys():
        return None
    return ExtraHours(**{
        f.name: sum(
            (getattr(m.extra_hours, f.name) for m in kept.values()), start=_ZERO
        )
        for f in fields(ExtraHours)
    })


def with_year_hours(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[WorkEvent, ...]:
    """Return the events of the run, each with its count of the year.

    Returns:
        The events in their order; unchanged where no rule counts, for the
        hours of another year and while the earlier months are unknown.
    """
    events = request.events
    if not counts_the_year(ccnl):
        return events
    closed = closed_hours(request)
    before: dict[str, Decimal] = {}
    if closed is not None:
        before = {f.name: getattr(closed, f.name) for f in fields(ExtraHours)}
    counted = list(events)
    dated = [
        (event.event_date, index, event)
        for index, event in enumerate(events)
        if isinstance(event, OvertimeEvent)
        and event.event_date.year == request.period_id.year
    ]
    for _, index, event in sorted(dated, key=itemgetter(0)):
        counted[index] = _counted(event, before)
    return tuple(counted)


def _counted(event: OvertimeEvent, before: dict[str, Decimal]) -> OvertimeEvent:
    """Return ``event`` with its counts, and add its hours to ``before``.

    Returns:
        The event with the counts the caller left out, where they are known.
    """
    for kinds, name, counts in _COUNTS:
        if event.kind not in kinds:
            continue
        stated = [getattr(event, c) for c in counts if getattr(event, c) is not None]
        start = stated[0] if stated else before.get(name)
        if start is None:
            continue
        missing: dict[str, Any] = {
            c: start for c in counts if getattr(event, c) is None
        }
        event = replace(event, **missing)
        before[name] = start + event.hours
    return event
