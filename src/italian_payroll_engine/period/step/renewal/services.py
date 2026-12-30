"""The pay a run taxes apart: the renewal increments and the supplements."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.borne.rules import with_taxed
from italian_payroll_engine.compensation.renewal_minimum.borne.services import (
    assessed,
    borne_by_employer,
)
from italian_payroll_engine.compensation.renewal_minimum.services import (
    renewal_settlement,
)
from italian_payroll_engine.period.step.services import (
    RunEvents,
    run_amounts,
    run_events,
)
from italian_payroll_engine.regime.nurse.rules import nurse_contribution_rate
from italian_payroll_engine.regime.room.rules import SubstituteRoom, shared_room

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.renewal_minimum.rules import (
        RenewalMinimumAssessment,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_renewal"]


def run_renewal(ctx: RunContext, events: RunEvents) -> RunEvents:
    """Settle event taxes net of contributions and the renewal on the minimo.

    Eligible nurses' overtime first takes its share of the actual worker
    contributions. Renewal increments and work-time supplements are then
    bounded by the remaining taxable of the run. If it cannot hold their
    gross amounts, post the events again on the room each regime keeps.

    Returns:
        The events with final tax postings and the renewal decision.
    """
    totals = events.totals
    if totals.nurse_overtime_gross:
        run = run_amounts(ctx, totals)
        rate = nurse_contribution_rate(
            totals.nurse_overtime_gross,
            ctx.monthly_gross + totals.inps_base,
            run.amounts.inps_employee,
            whole_euro=run.whole_euro,
        )
        ctx = replace(ctx, nurse_overtime_rate=rate)
        events = run_events(ctx)
    assessment = assessed(ctx, events.items)
    increment = Decimal(0)
    if assessment is not None:
        increment = borne_by_employer(ctx, assessment, events.items)
    totals = events.totals
    wanted = SubstituteRoom(totals.renewal_taxed, increment, totals.work_time_cap_used)
    apart = wanted.renewal + wanted.work_time
    if apart or increment:
        taxable = run_amounts(ctx, totals).amounts.period_taxable + apart
        room = shared_room(taxable, wanted)
        if room.renewal + room.work_time < apart:
            events = run_events(replace(ctx, substitute_room=room))
        increment = room.minimum
    if assessment is None:
        return events
    return _settled(ctx, events, assessment, increment)


def _settled(
    ctx: RunContext,
    events: RunEvents,
    assessment: RenewalMinimumAssessment,
    increment: Decimal,
) -> RunEvents:
    """Return ``events`` with the decision on the minimo and its tax.

    Returns:
        The events; the issues of an assessment the context does not hold
        join them.
    """
    if assessment.taxed_increment is not None:
        assessment = with_taxed(assessment, increment, ctx.var_pay_rules.rinnovo)
    settled = renewal_settlement(ctx, assessment)
    if ctx.renewal is None:
        settled = replace(settled, issues=assessment.issues)
    return RunEvents(
        settled.added_to(events.totals), events.items, events.entries + settled.entries
    )
