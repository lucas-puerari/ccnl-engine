"""The pay each extra-month window a termination liquidates is valued at.

A window that closed before the last promotion of the worker is paid at the
level in force when it closed: the Commercio quattordicesima of June keeps
the retribuzione in atto on 30 June (art. 221) even when a deferred payment
leaves it to the July termination, after a promotion of 1 July.  The
windows open at the promotion take the pay of the run.  Each extra month of a
worker paid by commission holds the average of its own window (arts. 224 and
225: the current year, the twelve months before), and the tredicesima of a CCNL that
says so the average shift premiums of its year.
"""

from __future__ import annotations

from dataclasses import replace
from itertools import starmap
from typing import TYPE_CHECKING

from italian_payroll_engine.period.context.request.chain.services import base_chain
from italian_payroll_engine.seniority.promotion.rules import before_promotion
from italian_payroll_engine.variable_pay.commission.rules import (
    extra_month_chain,
    extra_month_commission,
    with_commission,
)
from italian_payroll_engine.variable_pay.shift_average.rules import extra_month_average
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    extra_month_supplementary_average,
    thirteenth_presence_average,
    thirteenth_shift_average,
    with_shift_average,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["window_chains"]


def window_chains(ctx: RunContext) -> tuple[MonthlyPayChain, ...]:
    """Return the chain each settlement of ``ctx`` is paid at.

    Returns:
        One chain per entry of ``ctx.settlements``, in their order: the
        chain of the level before the promotion for a window that ended
        before it, :attr:`RunContext.ratei_chain` otherwise; empty when no
        window ended before a promotion and no extra month holds average
        commissions or shift premiums, so every one takes the ratei chain.
    """
    chains = _level_chains(ctx)
    ccnl, request = ctx.contract.ccnl, ctx.request
    competence = ctx.contract.tctx.competence
    paid = [
        extra_month_commission(ccnl, request, s.kind.value) for s in ctx.settlements
    ]
    whole = chains or (ctx.ratei_chain,) * len(paid)
    held = tuple(
        with_commission(
            with_commission(
                with_shift_average(
                    extra_month_average(chain, ccnl, request, s.kind.value, s.fraction),
                    thirteenth_shift_average(ccnl, request, s.kind.value),
                    ccnl,
                ),
                extra_month_supplementary_average(ccnl, request, s.kind.value),
                code="supplementary_average",
                description="deferred supplementary work in extra months",
            ),
            thirteenth_presence_average(ccnl, request, s.kind.value),
            code="thirteenth_presence_average",
            description="annual average of GPG night and risk allowances",
            tfr=False,
        )
        for chain, s in zip(whole, ctx.settlements, strict=True)
    )
    floored = tuple(
        extra_month_chain(chain, ccnl, request, settlement.kind.value, competence)
        for chain, settlement in zip(held, ctx.settlements, strict=True)
    )
    if not any(paid) and floored == whole:
        return chains
    return tuple(starmap(with_commission, zip(floored, paid, strict=True)))


def _level_chains(ctx: RunContext) -> tuple[MonthlyPayChain, ...]:
    """Return the chains of the level in force when each window closed.

    Returns:
        One chain per settlement, empty when no window ended before a
        promotion.
    """
    seniority = ctx.request.seniority
    promotion = None if seniority is None else seniority.promotion
    if seniority is None or promotion is None:
        return ()
    closed = [s.window.end < promotion.effective_on for s in ctx.settlements]
    if not any(closed):
        return ()
    before = replace(
        ctx.request,
        level_code=promotion.from_level,
        seniority=before_promotion(seniority),
    )
    level = ctx.contract.ccnl.level_by_code(promotion.from_level)
    old, _ = base_chain(before, replace(ctx.contract, level=level), ctx.worker_category)
    return tuple(old if c else ctx.ratei_chain for c in closed)
