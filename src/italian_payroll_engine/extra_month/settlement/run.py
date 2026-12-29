"""The extra-month settlement of one run, with the fourteenth offset."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.offset.services import (
    offset_terms,
    with_offset_issue,
)
from italian_payroll_engine.extra_month.settlement.services import settle_extra_months

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.extra_month.settlement.services import (
        ExtraMonthSettlement,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_settlement"]


def run_settlement(
    ctx: RunContext, chains: tuple[MonthlyPayChain, ...] = ()
) -> ExtraMonthSettlement:
    """Settle the extra months the run liquidates.

    The pre-existing extra month of the worker is credited against the
    fourteenth where the CCNL says so, and an unknown amount adds its
    missing-fact issue.  ``chains`` holds the pay of each settlement when
    a window is valued at other terms than the run (see
    :func:`~italian_payroll_engine.period.context.request.window_terms.window_chains`).

    Returns:
        The settlement of the run.
    """
    settlement = settle_extra_months(
        ctx.settlements,
        ctx.ratei_chain,
        ctx.cp,
        ctx.contract.tctx.payment,
        ctx.run_id,
        ctx.resolver,
        ctx.policy_context,
        *offset_terms(ctx),
        chains=chains,
    )
    return with_offset_issue(settlement, ctx)
