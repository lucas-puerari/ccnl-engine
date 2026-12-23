"""The outcomes a run computes once, from its context, for every step.

The contractual funds and the renewal regime on the minimo are read by the
items, the projection of the upcoming slots, the decisions and the issues of
the run: computed here once, they are fields of the context, so no step
recomputes them or keeps hidden state.

The funds of a month whose events leave no pay are those of a month not
worked: the employer owes the fixed shares, no share in percent and no
elemento distinto is due, and the worker's share is not withheld from a
payslip at zero.  A fund whose regulation suspends the contribution in an
unpaid leave (Fondo Est) posts nothing.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.compensation.renewal_minimum.services import assess_run
from ccnl_engine.compensation.sunday_holiday.services import sunday_holiday
from ccnl_engine.fund.health.services import contractual_funds
from ccnl_engine.period.step.input.services import variable_events
from ccnl_engine.run.models import RunKind
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["with_outcomes"]

#: Events that may leave a whole month without pay.
_UNPAID = (AbsenceEvent, SicknessEpisode, ParentalLeaveEvent)


def _without_pay(ctx: RunContext) -> bool:
    """Whether the events of a regular month deduct all of its pay.

    Returns:
        True when the pay of the month, with what its events pay and deduct
        and its holidays paid apart, is zero or less.
    """
    if ctx.run_kind is not RunKind.REGULAR or ctx.settlements:
        return False
    if not any(isinstance(e, _UNPAID) for e in ctx.request.events):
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


def with_outcomes(ctx: RunContext) -> RunContext:
    """Return ``ctx`` with its funds and its renewal regime assessed.

    Returns:
        The context, :attr:`~RunContext.funds` and
        :attr:`~RunContext.renewal` set.
    """
    unpaid = _without_pay(ctx)
    funds = contractual_funds(
        _fund_context(ctx) if unpaid else ctx, unpaid_leave=unpaid
    )
    return replace(ctx, funds=funds, renewal=assess_run(ctx))
