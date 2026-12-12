"""The outcomes a run computes once, from its context, for every step.

The contractual funds and the renewal regime on the minimo are read by the
items, the projection of the upcoming slots, the decisions and the issues of
the run: computed here once, they are fields of the context, so no step
recomputes them or keeps hidden state.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.compensation.renewal_minimum.services import assess_run
from ccnl_engine.fund.health.services import contractual_funds

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["with_outcomes"]


def with_outcomes(ctx: RunContext) -> RunContext:
    """Return ``ctx`` with its funds and its renewal regime assessed.

    Returns:
        The context, :attr:`~RunContext.funds` and
        :attr:`~RunContext.renewal` set.
    """
    return replace(ctx, funds=contractual_funds(ctx), renewal=assess_run(ctx))
