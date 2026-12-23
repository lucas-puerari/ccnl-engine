"""The renewal increment of the minimo, settled after the rest of the pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.renewal_minimum.borne.services import settled_renewal
from ccnl_engine.compensation.renewal_minimum.services import (
    renewal_minimum,
    renewal_settlement,
)
from ccnl_engine.period.step.services import RunEvents, run_amounts

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["run_renewal"]


def run_renewal(ctx: RunContext, events: RunEvents) -> RunEvents:
    """Settle the renewal regime on the minimo of the run.

    The increment is bounded by the ordinary taxable the run has without it,
    which only the contributions of the run give: the amounts are computed
    once for it, and only when there is an increment to tax.

    Returns:
        ``events`` with the decision and, for an increment taxed, its entry
        and its IRPEF base; unchanged when the regime is not assessed.
    """
    assessment = renewal_minimum(ctx)
    if assessment is None:
        return events
    if assessment.taxed_increment:
        taxable = run_amounts(ctx, events.totals).amounts.period_taxable
        settled = settled_renewal(ctx, assessment, events.items, taxable)
    else:
        settled = renewal_settlement(ctx, assessment)
    return RunEvents(
        settled.added_to(events.totals), events.items, events.entries + settled.entries
    )
