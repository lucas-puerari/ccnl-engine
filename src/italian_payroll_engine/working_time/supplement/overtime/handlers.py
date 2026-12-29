"""Pay an overtime event, and the amount of the shift it is worked on.

The amount is an allowance of the shift and not pay of the overtime: it has an
item of its own, taxed and kept out of the TFR base as on an ordinary shift.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import OvertimeEvent, ShiftWorkEvent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from italian_payroll_engine.working_time.handlers import _handle_standard
from italian_payroll_engine.working_time.supplement.policies import (
    SupplementPay,
    supplement_decision,
)
from italian_payroll_engine.working_time.tfr.rules import TfrShare, tfr_share

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["_handle_overtime", "shift_amount"]


def shift_amount(event: OvertimeEvent, terms: HourlyTerms) -> SupplementPay | None:
    """Return the amount of the shift the hours of ``event`` are worked on.

    Returns:
        ``rate * hours`` of the band whose ``overtime`` names the kind of the
        event and a role of the worker, the hours rested later included;
        ``None`` without one, or when the caller prices the event.
    """
    supplements = terms.supplements
    if supplements is None or event.multiplier is not None:
        return None
    held = terms.roles or frozenset()
    for band in supplements.supplement_bands:
        hours = band.overtime
        if hours is None or event.kind not in hours.kinds:
            continue
        period = band.rate.period_at(event.event_date)
        if held.isdisjoint(hours.roles) or period is None or period.value is None:
            continue
        rate = period.value
        return SupplementPay(money(event.hours * rate), band, rate, event.hours, None)
    return None


def _handle_overtime(event: OvertimeEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Handle an overtime event.

    Returns:
        The effect of the overtime, with the item, the decision and the bases
        of the amount of its shift when the CCNL pays one.
    """
    paid = _handle_standard(event, ctx)
    found = shift_amount(event, ctx.hourly)
    if found is None:
        return paid
    shift = ShiftWorkEvent(
        event.event_date,
        supplement_amount=found.amount,
        hours=event.hours,
        kind=ShiftKind.NIGHT,
    )
    added = _handle_standard(shift, replace(ctx, evt_id=f"{ctx.evt_id}_shift"))
    # The stated amount follows the band of the shift; this one has its own TFR.
    share = (
        TfrShare()
        if ctx.hourly.tfs
        else tfr_share(ctx.hourly.ccnl, shift, found.amount, found.band.tfr)
    )
    return replace(
        paid,
        items=[*paid.items, *added.items],
        intents=[*paid.intents, *added.intents],
        inps_delta=paid.inps_delta + added.inps_delta,
        tfr_delta=paid.tfr_delta + share.included,
        work_tfr=paid.work_tfr + share,
        irpef_delta=paid.irpef_delta + added.irpef_delta,
        substitute_delta=paid.substitute_delta + added.substitute_delta,
        regime_cap_used=paid.regime_cap_used + added.regime_cap_used,
        decisions=[
            *paid.decisions,
            supplement_decision(shift, found, ctx.hourly),
            *added.decisions,
        ],
        issues=[*paid.issues, *added.issues],
    )
