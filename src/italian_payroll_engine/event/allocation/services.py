"""Aggregate variable work events into accounting entries and totals."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.parental.hourly.cumulation import (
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
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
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
from italian_payroll_engine.pay_item.facade import CompetencePeriod, PayItem
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.regime.eligibility.rules import RegimeFacts
from italian_payroll_engine.regime.nurse.rules import NurseOvertimeBasis
from italian_payroll_engine.sickness.medical.validators import (
    check_medical_visit_overlap,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.month.validators import (
    check_absences_off_sick_days,
    month_issues,
)
from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.compensation.polling_duty.rules import PollingDutyTerms
    from italian_payroll_engine.event.allocation.stretch.services import StretchTerms
    from italian_payroll_engine.event.handlers import FringeThreshold
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver
    from italian_payroll_engine.regime.models import PreferentialTaxRegime
    from italian_payroll_engine.regime.room.rules import SubstituteRoom
    from italian_payroll_engine.termination.notice.services import NoticeTerms
    from italian_payroll_engine.variable_pay.models import TravelAllowanceRules
    from italian_payroll_engine.variable_pay.reinstatement.handlers import (
        ReinstatementTerms,
    )
    from italian_payroll_engine.variable_pay.travel.terms import TravelTerms
    from italian_payroll_engine.working_time.availability.handlers import (
        AvailabilityTerms,
    )
    from italian_payroll_engine.working_time.presence.handlers import PresenceTerms
    from italian_payroll_engine.working_time.standby.handlers import StandbyTerms


_NO_FACTS = RegimeFacts()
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
    order = processing_order(events)
    for i, event in order:
        _check_event_date(event, date_ctx, i)
    check_absences_off_sick_days(events)
    check_medical_visit_overlap(events)
    check_days_held_once(events, terms.employed)
    hourly = base_ctx.hourly
    mixed = any(isinstance(e, (*PAID_SUSPENSIONS, SicknessEpisode)) for e in events)
    room = changed_room(events, base_ctx) if mixed else None
    deductions = {} if mixed else changed_absences(events, base_ctx, None)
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
            sickness=replace(terms, history=acc.sickness, counted=acc.counted_units),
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
    cp: CompetencePeriod,
    payment_date: date,
    tag: str,
    date_ctx: EffectiveDateContext,
    resolver: PolicyResolver,
    context: PolicyContext,
    fringe_threshold: FringeThreshold,
    opening_fringe_ytd: Decimal = _ZERO,
    opening_fringe_taxed: Decimal = _ZERO,
    pdr_income_ceiling: Decimal | None = None,
    rinnovo_regime: PreferentialTaxRegime | None = None,
    work_time_regime: PreferentialTaxRegime | None = None,
    opening_work_time_cap: RegimeCapAccount | None = None,
    worker_facts: RegimeFacts = _NO_FACTS,
    overtime_bands: CCNLOvertimeBands | None = None,
    hourly: HourlyTerms | None = None,
    sickness: SicknessTerms | None = None,
    insured: InsuredTerms | None = None,
    travel_allowance: TravelAllowanceRules | None = None,
    standby: StandbyTerms | None = None,
    availability: AvailabilityTerms | None = None,
    presence: PresenceTerms | None = None,
    ccnl_travel: TravelTerms | None = None,
    leave: LeaveTerms | None = None,
    notice: NoticeTerms | None = None,
    polling_duty: PollingDutyTerms | None = None,
    cassa_edile_share: Decimal = _ZERO,
    substitute_room: SubstituteRoom | None = None,
    stretched: StretchTerms | None = None,
    backpay: ReinstatementTerms | None = None,
    nurse_overtime_regime: PreferentialTaxRegime | None = None,
    nurse_overtime_rate: Decimal | None = None,
) -> tuple[_EventTotals, tuple[PayItem, ...], tuple[LedgerEntry, ...]]:
    """Translate variable work events into accounting entries and aggregated totals.

    The work-time regime cap starts from ``opening_work_time_cap`` and grows
    after each eligible supplement, so later events of the run only get the
    substitute rate on what is left of the annual cap.  Without
    ``overtime_bands`` an overtime event without a multiplier is rejected,
    without ``hourly`` a work-time event without the caller's rate or amount.
    ``sickness`` holds the rules and recorded episodes a sickness episode is
    paid with; each episode and its deducted units are recorded before the
    next event.  ``leave`` and ``polling_duty`` decide a leave and a day of
    electoral duty.  ``cassa_edile_share`` is the share of a bilateral fund
    contribution the INPS base takes, ``substitute_room`` the most the events
    tax apart, ``stretched`` the pay of the days of a month that changes terms.

    Returns:
        Tuple of ``(_EventTotals, pay_items, ledger_entries)``.
    """
    check_cumulation(events, None if insured is None else insured.hourly_clause)
    opening_cap = opening_work_time_cap or RegimeCapAccount()
    terms = sickness or SicknessTerms()
    acc = _EventAccumulator(
        opening_fringe_ytd, opening_fringe_taxed, opening_cap, opening_cap
    )
    acc.sickness = terms.history
    base_ctx = _EventHandlerCtx(
        evt_id="",
        cp=cp,
        payment_date=payment_date,
        resolver=resolver,
        context=context,
        fringe_threshold=fringe_threshold,
        cumulative_fringe=acc.cumulative_fringe,
        cumulative_taxed=acc.cumulative_taxed,
        pdr_income_ceiling=pdr_income_ceiling,
        rinnovo_regime=rinnovo_regime,
        work_time_regime=work_time_regime,
        work_time_cap=acc.work_time_cap,
        worker_facts=worker_facts,
        overtime_bands=overtime_bands or CCNLOvertimeBands(),
        hourly=hourly or HourlyTerms(),
        sickness=terms,
        insured=insured,
        travel_allowance=travel_allowance,
        standby=standby,
        availability=availability,
        presence=presence,
        ccnl_travel=ccnl_travel,
        leave=leave,
        notice=notice,
        polling_duty=polling_duty,
        cassa_edile_share=cassa_edile_share,
        substitute_room=substitute_room,
        stretched=stretched,
        calendar_advance=None if stretched is None else CalendarAdvance(),
        backpay=backpay,
        nurse_overtime_regime=nurse_overtime_regime,
        nurse_overtime_basis=NurseOvertimeBasis(nurse_overtime_rate),
    )
    _run_handlers(events, base_ctx, (tag, date_ctx), acc)
    return (
        acc.totals(),
        tuple(acc.items),
        _post(tuple(acc.intents), cp, payment_date),
    )
