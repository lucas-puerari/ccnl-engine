"""Handler of the travel allowance within the limit of a continuous stay."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.variable_pay.travel.handlers import _handle_travel_allowance
from italian_payroll_engine.working_time.travel.receipts.rules import (
    mission_cutoff,
    paid_mission_days,
)

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

__all__ = ["_handle_mission"]


def _handle_mission(event: TravelAllowanceEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Apply any continuous mission limit before pricing eligible travel.

    Returns:
        The payment and decision, or just the cutoff decision if all days are out.
    """
    terms = ctx.ccnl_travel
    rules = None if terms is None else terms.resolved(event.event_date)
    mission = None if rules is None else rules.mission_expenses
    limit = None if mission is None else mission.continuous_limit
    if limit is None:
        return _handle_travel_allowance(event, ctx)
    days = paid_mission_days(event, limit)
    if days == event.days:
        return _handle_travel_allowance(event, ctx)
    decision = mission_cutoff(event, limit, days, ctx.hourly.version)
    if not days:
        return EventEffect(decisions=[decision])
    effect = _handle_travel_allowance(replace(event, days=days), ctx)
    return replace(effect, decisions=[*effect.decisions, decision])
