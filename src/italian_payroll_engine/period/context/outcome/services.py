"""The outcomes a run computes once, from its context, for every step.

The contractual funds and the renewal regime on the minimo are read by the
items, the projection of the upcoming slots, the decisions and the issues of
the run: computed here once, they are fields of the context, so no step
recomputes them or keeps hidden state.

The funds of a month whose events leave no pay are those of a month not
worked: the employer owes the fixed shares, no share in percent and no
elemento distinto is due, and the worker's share is not withheld from a
payslip at zero.  A fund whose regulation suspends the contribution in an
unpaid leave (Fondo Est) posts nothing in a month wholly in one, paid in part
or not (:func:`~italian_payroll_engine.period.context.outcome.rules.in_unpaid_leave`).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.services import assess_run
from italian_payroll_engine.compensation.sunday_holiday.services import sunday_holiday
from italian_payroll_engine.fund.health.services import FundOutcome, contractual_funds
from italian_payroll_engine.period.context.outcome.rules import (
    UNPAID_KINDS,
    in_unpaid_leave,
)
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["with_outcomes"]


def _without_pay(ctx: RunContext) -> bool:
    """Whether the events of a regular month deduct all of its pay.

    Returns:
        True when the pay of the month, with what its events pay and deduct
        and its holidays paid apart, is zero or less.
    """
    if ctx.run_kind is not RunKind.REGULAR or ctx.settlements:
        return False
    if not any(isinstance(e, UNPAID_KINDS) for e in ctx.request.events):
        return False
    _, _, entries = variable_events(ctx)
    pay = ctx.monthly_gross + run_net(entries) + sunday_holiday(ctx).amount
    return pay <= 0


def _fund_context(ctx: RunContext) -> RunContext:
    """Return the context the funds of a month without pay are read in.

    Returns:
        ``ctx`` with the pay of a month not worked.
    """
    proration = replace(ctx.proration, idle=True)
    return replace(ctx, chain=proration.apply(ctx.chain), proration=proration)


def _inps_pay(ctx: RunContext) -> Decimal:
    """Return the pay of the run in its INPS base, for a fund that reads it.

    Returns:
        The gross of the run with its events and settlements, before the
        funds, the minimum base and the rounding; zero without such a fund.
    """
    funds = ctx.contract.ccnl.parameters.health_funds
    if not any(f.rate_base == "inps_pay" for f in funds):
        return Decimal(0)
    events = run_events(replace(ctx, funds=FundOutcome()))
    return ctx.monthly_gross + events.totals.inps_base


def with_outcomes(ctx: RunContext) -> RunContext:
    """Return ``ctx`` with its funds and its renewal regime assessed.

    Returns:
        The context, :attr:`~RunContext.funds` and
        :attr:`~RunContext.renewal` set.
    """
    unpaid = _without_pay(ctx)
    ctx = replace(ctx, inps_pay=_inps_pay(ctx))
    funds = contractual_funds(
        _fund_context(ctx) if unpaid else ctx,
        unpaid_leave=in_unpaid_leave(ctx, without_pay=unpaid),
    )
    return replace(ctx, funds=funds, renewal=assess_run(ctx))
