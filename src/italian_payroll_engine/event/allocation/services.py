"""Aggregate variable work events into accounting entries and totals."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.absence.insured.parental.hourly.cumulation.validators import (  # noqa: E501
    check_cumulation,
)
from italian_payroll_engine.absence.month.room.rules import (
    HOURLY_SUSPENSIONS,
    PAID_SUSPENSIONS,
    absence_method,
    absent_days,
    deduction_order,
)
from italian_payroll_engine.absence.month.room.validators import check_days_held_once
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation.rules import processing_order
from italian_payroll_engine.event.allocation.stretch.services import (
    by_stretch,
    changed_absences,
    changed_room,
    on_its_days,
    stretch_issues,
)
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    ArrearsEvent,
    NoticeIndemnityEvent,
    WorkEvent,
)
from italian_payroll_engine.event.registry.handlers import (
    _HANDLER_REGISTRY,
    _EventHandlerCtx,
    _EventHandlerFn,
)
from italian_payroll_engine.event.total.handlers import (
    _EventAccumulator,
    _EventTotals,
)
from italian_payroll_engine.ledger.models import LedgerEntry
from italian_payroll_engine.ledger.posting.services import post as _post
from italian_payroll_engine.pay_item.facade import PayItem
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.sickness.medical.services import counts_appointments
from italian_payroll_engine.sickness.medical.validators import (
    check_medical_visit_overlap,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.month.validators import (
    check_absences_off_sick_days,
    month_issues,
)
from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
from italian_payroll_engine.working_time.supplement.policies import (
    check_shift_exclusivity,
)

_MAX_MONTHLY_HOURS = Decimal(240)
#: What two halves of a month can leave of its pay by rounding alone.
_CENTS = Decimal(1)


def _check_event_date(
    event: WorkEvent, date_ctx: EffectiveDateContext, idx: int
) -> None:
    """Raise InvalidInputError if event is invalid for the competence period.

    Raises:
        InvalidInputError: When any validation fails.
    """
    if isinstance(event, ArrearsEvent | NoticeIndemnityEvent):
        return
    if isinstance(event, PAID_SUSPENSIONS):
        if event.within(date_ctx.period_start, date_ctx.period_end) is None:
            msg = (
                f"event {idx} ({type(event).__name__}) does not touch period "
                f"[{date_ctx.period_start}, {date_ctx.period_end}]"
            )
            raise InvalidInputError(msg)
        return
    if isinstance(event, SicknessEpisode):
        if event.within(date_ctx.period_start, date_ctx.period_end) is None:
            msg = (
                f"event {idx} (SicknessEpisode) from {event.started_on} to "
                f"{event.ended_on} does not touch period "
                f"[{date_ctx.period_start}, {date_ctx.period_end}]"
            )
            raise InvalidInputError(msg)
        return
    if not date_ctx.contains(event.event_date):
        msg = (
            f"event {idx} ({type(event).__name__}) event_date {event.event_date} "
            f"is outside period [{date_ctx.period_start}, {date_ctx.period_end}]: "
            "calculate the run of its month again with it"
        )
        raise InvalidInputError(msg)
    if isinstance(event, AbsenceEvent) and (
        event.hours <= _ZERO or event.hours > _MAX_MONTHLY_HOURS
    ):
        msg = (
            f"event {idx} (AbsenceEvent) hours={event.hours} is invalid: "
            f"must be > 0 and <= {_MAX_MONTHLY_HOURS} per period"
        )
        raise InvalidInputError(msg)


def _handler_of(event: WorkEvent) -> _EventHandlerFn:
    """Return the registered handler of ``event``.

    Returns:
        The handler function of the event type.

    Raises:
        TypeError: When an event type has no registered handler (should never
            occur in practice; indicates a missing registry entry).
    """
    handler = _HANDLER_REGISTRY.get(type(event))
    if handler is None:  # pragma: no cover
        msg = f"No handler registered for event type {type(event).__name__}"
        raise TypeError(msg)
    return handler


def _run_handlers(
    events: tuple[WorkEvent, ...],
    base_ctx: _EventHandlerCtx,
    run: tuple[str, EffectiveDateContext],
    acc: _EventAccumulator,
) -> None:
    """Run the handler of each event, then check the sick days of the month.

    Each handler sees the fringe totals, the work-time cap and the sickness
    episodes and units of the earlier events.  An unpaid absence on a sick day is
    rejected first; the leaves without employer pay take what is left of the month.
    """
    tag, date_ctx = run
    terms = base_ctx.sickness
    insured_rules = getattr(base_ctx.insured, "rules", None)
    injury = getattr(insured_rules, "injury", None)
    count_visits = counts_appointments(terms)
    order = processing_order(
        events,
        count_visits=count_visits,
        shared_injury_pool=getattr(injury, "shared_comporto", False),
    )
    for i, event in order:
        _check_event_date(event, date_ctx, i)
    check_absences_off_sick_days(events)
    check_medical_visit_overlap(events, count_hours=count_visits)
    check_days_held_once(events, terms.employed)
    hourly = base_ctx.hourly
    check_shift_exclusivity(events, hourly)
    mixed = any(isinstance(e, (*PAID_SUSPENSIONS, SicknessEpisode)) for e in events)
    room = changed_room(events, base_ctx) if mixed else None
    deductions = {} if mixed else changed_absences(events, base_ctx, None)
    reference = terms.net_reference
    for i, event, part in by_stretch(order, base_ctx):
        absence = isinstance(event, AbsenceEvent)
        if absence and room is not None:
            deductions = changed_absences(events, base_ctx, room)
        ctx = replace(
            base_ctx,
            evt_id=f"{tag}_evt{i}",
            hourly=replace(hourly, deduction=deductions.get(i)),
            cumulative_fringe=acc.cumulative_fringe,
            cumulative_taxed=acc.cumulative_taxed,
            work_time_cap=acc.work_time_cap,
            substitute_room=acc.room_left(base_ctx.substitute_room),
            nurse_overtime_basis=replace(
                base_ctx.nurse_overtime_basis, before=acc.nurse_overtime_gross
            ),
            sickness=replace(
                terms,
                history=acc.sickness,
                counted=acc.counted_units,
                net_reference=reference
                and reference.advance(
                    acc.inps,
                    insured=DayCover.INSURER in acc.covers,
                ),
            ),
        )
        ctx = on_its_days(ctx, event, part, room=room, index=i)
        effect = _handler_of(event)(event, ctx)
        if room is not None and not absence and deduction_order(event) is not None:
            hours = isinstance(event, HOURLY_SUSPENSIONS)
            room = room.after(effect.deducted, hours=hours)
        acc.add(event, effect)
    acc.issues = stretch_issues(base_ctx, acc.issues)
    quota = None if terms.quota is None else terms.quota.method
    acc.issues.extend(
        month_issues(
            events,
            terms,
            frozenset(acc.sick_days),
            acc.sick_units,
            absent=absent_days(events, terms.employed),
            pay_left=None if room is None else room.pay - acc.absences > _CENTS,
            one_quota=quota is absence_method(hourly),
        )
    )


def _process_events(
    events: tuple[WorkEvent, ...],
    base_ctx: _EventHandlerCtx,
    tag: str,
    date_ctx: EffectiveDateContext,
) -> tuple[_EventTotals, tuple[PayItem, ...], tuple[LedgerEntry, ...]]:
    """Post variable work events using the opening handler context.

    The fringe totals, work-time cap and sickness history in ``base_ctx``
    are the opening balances; the accumulator updates them for later events.

    Returns:
        Tuple of ``(_EventTotals, pay_items, ledger_entries)``.
    """
    insured = base_ctx.insured
    check_cumulation(events, None if insured is None else insured.hourly_clause)
    opening_cap = base_ctx.work_time_cap
    acc = _EventAccumulator(
        base_ctx.cumulative_fringe, base_ctx.cumulative_taxed, opening_cap, opening_cap
    )
    acc.sickness = base_ctx.sickness.history
    base_ctx = replace(
        base_ctx,
        calendar_advance=None if base_ctx.stretched is None else CalendarAdvance(),
    )
    _run_handlers(events, base_ctx, (tag, date_ctx), acc)
    return (
        acc.totals(),
        tuple(acc.items),
        _post(tuple(acc.intents), base_ctx.cp, base_ctx.payment_date),
    )
