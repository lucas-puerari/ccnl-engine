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
from italian_payroll_engine.regime.room.rules import SubstituteRoom, shared_room

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.renewal_minimum.rules import (
        RenewalMinimumAssessment,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_renewal"]


def run_renewal(ctx: RunContext, events: RunEvents) -> RunEvents:
    """Settle the renewal regime on the minimo, within the taxable of the run.

    The pay under the substitute taxes is bounded by the taxable the run has
    with all of it inside, which only the contributions of the run give: the
    amounts are computed once for it, and only when some pay is taxed apart.
    When it does not hold them all the events are posted again on the room
    each regime keeps (:mod:`~italian_payroll_engine.regime.room.rules`).

    Returns:
        ``events`` with the decision on the minimo and, for an increment
        taxed, its entry and its IRPEF base.
    """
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
