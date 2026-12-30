"""The pay an event of a month whose terms change is measured on.

The month pays the mean of its stretches, but a day of sickness or suspension
takes off and is paid what that day is worth; an hour of overtime, night work
or absence, a day of electoral duty and a trip take the pay of their day.
A single non-sickness suspension covering the entire month still uses the
mean for the whole-month deduction. The bound of the month on its absences
counts each day at the quota of its stretch.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.absence.hour.rules import share_on
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.month.room.models import StretchQuota
from italian_payroll_engine.absence.month.room.quota.rules import day_quota
from italian_payroll_engine.absence.month.room.rules import (
    PAID_SUSPENSIONS,
    UNPAID_LEAVES,
    quota_days,
    suspended_days,
)
from italian_payroll_engine.absence.month.room.services import (
    insured_in_room,
    month_room,
    rest_deductions,
)
from italian_payroll_engine.absence.month.services import month_deductions
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    ArrearsEvent,
    NoticeIndemnityEvent,
)
from italian_payroll_engine.event.total.policies import EVENT_FEATURES
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator, Mapping
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.absence.month.models import MonthDeduction
    from italian_payroll_engine.absence.month.room.models import MonthRoom
    from italian_payroll_engine.compensation.change.stretch.models import MonthChains
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.polling_duty.rules import PollingDutyTerms
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.sickness.term.rules import SicknessTerms
    from italian_payroll_engine.variable_pay.travel.terms import TravelTerms
    from italian_payroll_engine.working_time.availability.handlers import (
        AvailabilityTerms,
    )
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
    from italian_payroll_engine.working_time.standby.handlers import StandbyTerms

__all__ = [
    "MEAN_PAY",
    "DayTerms",
    "StretchTerms",
    "by_stretch",
    "changed_absences",
    "changed_room",
    "on_its_days",
    "stretch_issues",
]

MEAN_PAY = "month_of_a_change_at_mean_pay"

#: The events paid at the pay of their days, a side of a change at a time.
_BY_DAY = (SicknessEpisode, *PAID_SUSPENSIONS)
_NOT_OF_A_DAY = (ArrearsEvent, NoticeIndemnityEvent, *_BY_DAY)


@dataclass(frozen=True)
class Part:
    """The days of an event on one side of a change.

    Attributes:
        first: The first of them.
        last: The last of them.
        later: Whether another side of the event comes before.
        final: Whether this is the last side of the event.
    """

    first: date
    last: date
    later: bool
    final: bool


@dataclass(frozen=True)
class DayTerms:
    """The terms of the run at the level and the weekly hours of some days."""

    sickness: SicknessTerms
    insured: InsuredTerms
    hourly: HourlyTerms
    overtime_bands: CCNLOvertimeBands
    standby: StandbyTerms
    availability: AvailabilityTerms
    polling_duty: PollingDutyTerms
    travel: TravelTerms


@dataclass(frozen=True)
class StretchTerms:
    """What the events of a month whose terms change are paid with.

    Attributes:
        chains: The chains of the month and of its stretches.
        terms_of: The terms of the stretch at a position, on a chain and its
            full-time chain.
    """

    chains: MonthChains
    terms_of: Callable[[int, MonthlyPayChain, MonthlyPayChain], DayTerms]


def _span(event: WorkEvent, terms: SicknessTerms) -> tuple[date, date] | None:
    """Return the first and last day of ``event`` the month pays.

    Returns:
        The days of a sickness or a suspension, after that of an injury,
        which the employer pays whole; ``None`` for another event or without
        such a day.
    """
    if terms.employed is None or not isinstance(event, _BY_DAY):
        return None
    first, last = terms.employed
    if isinstance(event, WorkInjuryEvent):
        first = max(first, event.injury_on + timedelta(days=1))
    return event.within(first, last)


def changed_room(
    events: tuple[WorkEvent, ...], ctx: _EventHandlerCtx
) -> MonthRoom | None:
    """Return what the leaves without employer pay may deduct in the month.

    Returns:
        :func:`~italian_payroll_engine.absence.month.room.services.month_room` of the
        run, with the quota of each stretch of a month whose terms change.
    """
    quotas: tuple[StretchQuota, ...] = ()
    if ctx.stretched is not None:
        chains, terms_of = ctx.stretched.chains, ctx.stretched.terms_of
        sides = (
            (first, terms_of(n, chain, chains.full_stretches[n]))
            for n, (first, chain) in enumerate(chains.stretches)
        )
        quotas = tuple(
            StretchQuota(first, day_quota(side.insured.pay))
            for first, side in sides
            if side.insured.pay
        )
    return month_room(events, ctx.hourly, ctx.insured, quotas)


def _at_mean(event: WorkEvent, span: tuple[date, date], room: MonthRoom | None) -> bool:
    """Keep the whole-month deduction rule for a single full-calendar leave.

    Returns:
        Whether the suspension holds every calendar day of the month.
    """
    first, last = span
    return (
        room is not None
        and room.covered
        and not isinstance(event, SicknessEpisode)
        and first.day == 1
        and (last + timedelta(days=1)).day == 1
        and len(suspended_days(event, span)) == last.day
    )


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
        span = _span(event, ctx.sickness) if ctx.stretched is not None else None
        if span is None or _at_mean(event, span, room):
            yield position, event, None
            continue
        suspension = cast("SicknessEpisode", event)
        parts = tuple(
            (first, last)
            for first, last in present(ctx.stretched).chains.parts(*span)
            if suspension.within(first, last) is not None
        )
        for n, (first, last) in enumerate(parts):
            yield (
                position,
                event,
                Part(first, last, first > span[0], n == len(parts) - 1),
            )


def on_its_days(
    ctx: _EventHandlerCtx,
    event: WorkEvent,
    part: Part | None,
    *,
    room: MonthRoom | None = None,
    index: int = 0,
) -> _EventHandlerCtx:
    """Return the event context at its dated pay, with any leave deduction cap.

    Returns:
        The dated terms; for an unpaid leave, only its final part may deduct
        the whole remainder of a covered month.
    """
    dated = _dated_context(ctx, event, part)
    if not isinstance(event, UNPAID_LEAVES):
        return dated
    insured = insured_in_room(
        dated.insured, room, index, final=part is None or part.final
    )
    return replace(dated, insured=insured)


def _dated_context(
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
    if ctx.stretched is None or (part is None and isinstance(event, _NOT_OF_A_DAY)):
        return ctx
    # A trip names only the date its block of days is of.
    days: tuple[date, ...] = (event.event_date,)
    hours: tuple[Decimal, ...] = ()
    if part is not None:
        days = (part.first,)
    elif isinstance(event, AbsenceEvent):
        days = quota_days(event, ctx.hourly)
        hours = tuple(share_on(day, ctx.hourly) for day in days)
    elif isinstance(event, PollingDutyEvent):
        days = event.days
    of_days = ctx.stretched.terms_of(*ctx.stretched.chains.over(days, hours))
    run = ctx.hourly
    ctx = replace(
        ctx,
        hourly=replace(
            of_days.hourly,
            pay_chain=run.pay_chain,
            holiday_paid=run.holiday_paid,
            deduction=run.deduction,
        ),
        overtime_bands=of_days.overtime_bands,
        standby=of_days.standby,
        availability=of_days.availability,
        polling_duty=of_days.polling_duty,
        ccnl_travel=of_days.travel,
    )
    if part is None:
        return ctx
    span, terms = (part.first, part.last), ctx.sickness
    return replace(
        ctx,
        evt_id=f"{ctx.evt_id}_from_{part.first.day}" if part.later else ctx.evt_id,
        sickness=replace(
            of_days.sickness,
            employed=span,
            history=terms.history,
            counted=terms.counted,
        ),
        insured=replace(of_days.insured, employed=span),
    )


def changed_absences(
    events: tuple[WorkEvent, ...], ctx: _EventHandlerCtx, room: MonthRoom | None
) -> Mapping[int, MonthDeduction]:
    """Return what the unpaid absences deduct, each at the terms of its days.

    Returns:
        :func:`.month_deductions` of the run, or after the other suspensions,
        with their ``room``, :func:`.rest_deductions`.
    """

    def own(event: AbsenceEvent) -> HourlyTerms:
        return on_its_days(ctx, event, None).hourly

    if ctx.insured is not None and ctx.insured.week is not None:
        return {}
    if room is None:
        # The limit of a month whose level alone changes is all at the last one.
        dated = own if ctx.hourly.hours_changes else lambda _: ctx.hourly
        return month_deductions(events, ctx.hourly, dated)
    return rest_deductions(events, ctx.hourly, room, own)


def stretch_issues(
    ctx: _EventHandlerCtx,
    events: tuple[WorkEvent, ...],
    room: MonthRoom | None,
    issues: list[CalculationIssue],
) -> list[CalculationIssue]:
    """Return the issues of the events, those of two sides of a change once.

    Returns:
        ``issues`` in a month whose terms do not change; else each once, and
        a notice for a full-calendar suspension kept at the mean pay.
    """
    if ctx.stretched is None:
        return issues
    found = [issue for n, issue in enumerate(issues) if issue not in issues[:n]]
    at_mean = ((event, _span(event, ctx.sickness)) for event in events)
    return found + [
        CalculationIssue(
            code=MEAN_PAY,
            message=(
                f"the pay changes inside the month: the days from {span[0]} to "
                f"{span[1]} are deducted and paid at the mean pay of the month, "
                "not each at its own, to preserve the whole-month deduction"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=EVENT_FEATURES[type(event)],
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for event, span in at_mean
        if span is not None and _at_mean(event, span, room)
    ]
