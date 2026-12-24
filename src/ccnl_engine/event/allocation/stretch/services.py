"""The pay an event of a month whose terms change is measured on.

The month pays the mean of its stretches, but a day of sickness or suspension
takes off and is paid what that day is worth; an hour of overtime, night work
or absence, a day of electoral duty and a trip take the pay of their day.  A
month no payable day of which is worked keeps the mean: only that leaves
nothing of it.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta
from typing import TYPE_CHECKING, cast

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.absence.month.room.rules import PAID_SUSPENSIONS, UNPAID_LEAVES
from ccnl_engine.compensation.polling_duty.inputs import PollingDutyEvent
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.event.facade import AbsenceEvent, ArrearsEvent, NoticeIndemnityEvent
from ccnl_engine.event.total.handlers import EVENT_FEATURES
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.types import present
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator
    from datetime import date

    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.absence.month.room.models import MonthRoom
    from ccnl_engine.compensation.change.stretch.models import MonthChains
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.polling_duty.rules import PollingDutyTerms
    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.event.handlers import _EventHandlerCtx
    from ccnl_engine.sickness.term.rules import SicknessTerms
    from ccnl_engine.variable_pay.travel.terms import TravelTerms

__all__ = [
    "MEAN_PAY",
    "StretchTerms",
    "by_stretch",
    "on_its_days",
    "stretch_issues",
]

MEAN_PAY = "month_of_a_change_at_mean_pay"

#: The events with the pay of their days; a leave without employer pay is
#: bound by what the month leaves, which is priced on the mean.
_BY_DAY = tuple(
    kind for kind in (SicknessEpisode, *PAID_SUSPENSIONS) if kind not in UNPAID_LEAVES
)
_NOT_OF_A_DAY = (
    ArrearsEvent,
    NoticeIndemnityEvent,
    SicknessEpisode,
    *PAID_SUSPENSIONS,
)


@dataclass(frozen=True)
class Part:
    """The days of an event on one side of a change.

    Attributes:
        first: The first of them.
        last: The last of them.
        stretch: Position of the stretch of the month they are on.
        later: Whether another side of the event comes before.
    """

    first: date
    last: date
    stretch: int
    later: bool


@dataclass(frozen=True)
class StretchTerms:
    """What the events of a month whose terms change are paid with.

    Attributes:
        chains: The chains of the month and of its stretches.
        suspension: The sickness and insured terms of a stretch.
        paid_day: What a day of electoral duty and a trip are paid on, on a
            chain and its full-time chain.
    """

    chains: MonthChains
    suspension: Callable[[int], tuple[SicknessTerms, InsuredTerms]]
    paid_day: Callable[
        [MonthlyPayChain, MonthlyPayChain], tuple[PollingDutyTerms, TravelTerms]
    ]


def _span(event: WorkEvent, terms: SicknessTerms) -> tuple[date, date] | None:
    """Return the first and last day of ``event`` the month pays.

    Returns:
        The days of a sickness or a suspension, after that of an injury,
        which the employer pays whole; ``None`` for another event or without
        such a day.
    """
    if terms.employed is None or not isinstance(
        event, (SicknessEpisode, *PAID_SUSPENSIONS)
    ):
        return None
    first, last = terms.employed
    if isinstance(event, WorkInjuryEvent):
        first = max(first, event.injury_on + timedelta(days=1))
    return event.within(first, last)


def _worked(room: MonthRoom | None) -> bool:
    return room is None or not room.covered


def by_stretch(
    order: Iterable[tuple[int, WorkEvent]],
    ctx: _EventHandlerCtx,
    room: MonthRoom | None,
) -> Iterator[tuple[int, WorkEvent, Part | None]]:
    """Yield the events of the run, one side of a change at a time.

    A sickness or a suspension across a change is paid as one that crosses
    two months: its handler runs on the days of each side.

    Yields:
        The position, the event and the days with the stretch they are on;
        ``None`` for an event the pay of its day or of the month measures.
    """
    for position, event in order:
        by_day = ctx.stretched is not None and isinstance(event, _BY_DAY)
        span = _span(event, ctx.sickness) if by_day and _worked(room) else None
        if span is None:
            yield position, event, None
            continue
        suspension = cast("SicknessEpisode", event)
        for first, last, n in present(ctx.stretched).chains.parts(*span):
            if suspension.within(first, last) is not None:
                yield position, event, Part(first, last, n, later=first > span[0])


def on_its_days(
    ctx: _EventHandlerCtx, event: WorkEvent, part: Part | None
) -> _EventHandlerCtx:
    """Return ``ctx`` with the pay in force on the days of ``event``.

    Args:
        ctx: The context of the event, at the mean pay of the month.
        event: The event to pay.
        part: The days of the event to pay, of :func:`by_stretch`.

    Returns:
        ``ctx`` itself in a month whose terms do not change, and for an event
        the pay of the month measures.
    """
    stretched, terms = ctx.stretched, ctx.sickness
    if stretched is None:
        return ctx
    if part is not None:
        sickness, insured = stretched.suspension(part.stretch)
        span = (part.first, part.last)
        full = stretched.chains.full_stretches[part.stretch]
        return replace(
            ctx,
            evt_id=f"{ctx.evt_id}_from_{part.first.day}" if part.later else ctx.evt_id,
            hourly=replace(ctx.hourly, chain=full),
            sickness=replace(
                sickness, employed=span, history=terms.history, counted=terms.counted
            ),
            insured=replace(insured, employed=span),
        )
    if isinstance(event, _NOT_OF_A_DAY):
        return ctx
    # A trip names only the date its block of days is of.
    days: tuple[date, ...] = (event.event_date,)
    if isinstance(event, (AbsenceEvent, PollingDutyEvent)):
        days = event.days
    chain, full = stretched.chains.over(days)
    ctx = replace(ctx, hourly=replace(ctx.hourly, chain=full))
    if not isinstance(event, (PollingDutyEvent, TravelAllowanceEvent)):
        return ctx
    polling_duty, travel = stretched.paid_day(chain, full)
    return replace(ctx, polling_duty=polling_duty, ccnl_travel=travel)


def stretch_issues(
    ctx: _EventHandlerCtx,
    events: tuple[WorkEvent, ...],
    room: MonthRoom | None,
    issues: list[CalculationIssue],
) -> list[CalculationIssue]:
    """Return the issues of the events, those of two sides of a change once.

    Returns:
        ``issues`` in a month whose terms do not change; else each once, and
        a notice for each sickness or suspension paid at the mean pay: a
        leave without employer pay, or any in a month without a day worked.
    """
    if ctx.stretched is None:
        return issues
    found = [issue for n, issue in enumerate(issues) if issue not in issues[:n]]
    at_mean = (
        (event, _span(event, ctx.sickness))
        for event in events
        if isinstance(event, UNPAID_LEAVES) or not _worked(room)
    )
    return found + [
        CalculationIssue(
            code=MEAN_PAY,
            message=(
                f"the pay changes inside the month: the days from {span[0]} to "
                f"{span[1]} are deducted and paid at the mean pay of the month, "
                "not each at its own, because no day is worked or the leave has "
                "no pay from the employer"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=EVENT_FEATURES[type(event)],
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for event, span in at_mean
        if span is not None
    ]
