"""The contractual funds of a run, assessed once with its context."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.fund.health.services import contractual_funds

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.services import FundOutcome
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_funds"]


def run_funds(ctx: RunContext) -> FundOutcome:
    """Return :func:`contractual_funds` of the run, as its context holds it.

    Items, the projection of the upcoming slots, the decisions and the issues
    of a run all read the same outcome.

    Returns:
        The outcome of the funds of the run; computed now for a context
        built without it.
    """
    return contractual_funds(ctx) if ctx.funds is None else ctx.funds
