"""The contractual funds of a run, computed once and shared by its steps."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ccnl_engine.fund.health.services import FundOutcome, contractual_funds

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["run_funds"]


def run_funds(ctx: RunContext) -> FundOutcome:
    """Return :func:`contractual_funds` of the run, computed on the first call.

    Items, the projection of the upcoming slots, the decisions and the issues
    of a run all read the same outcome.

    Returns:
        The outcome of the funds of the run.
    """
    if "contractual_funds" not in ctx.memo:
        ctx.memo["contractual_funds"] = contractual_funds(ctx)
    return cast("FundOutcome", ctx.memo["contractual_funds"])
