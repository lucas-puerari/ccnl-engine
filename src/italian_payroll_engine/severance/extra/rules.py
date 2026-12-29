"""The TFR a run accrues beside the share of its pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.fixed_term.tfr.rules import (
    non_ordinary_tfr,
    overtime_tfr,
)
from italian_payroll_engine.compensation.home_work.policies import home_work_tfr
from italian_payroll_engine.compensation.hourly.supplementary.rules import (
    supplementary_tfr,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["extra_tfr_quota"]


def extra_tfr_quota(ctx: RunContext) -> Decimal:
    """Return the TFR quotas of the run that are no share of its TFR base.

    Returns:
        That of the non-occasional overtime, nights and holidays of a fixed-term
        worker, of the
        supplementary hours and of the pay of a home worker. Art. 2120 c. 3
        c.c. and art. 21 c. 5 D.Lgs. 148/2015 count pay lost to a solidarity
        contract in the TFR of every worker, regardless of collective agreement.
    """
    contract, events = ctx.contract, ctx.request.events
    day = contract.tctx.competence
    overtime = overtime_tfr(contract.ccnl, contract.level, events, day)
    nights = non_ordinary_tfr(contract.ccnl, contract.level, events, day)
    lost = ctx.request.solidarity_lost_tfr_pay
    solidarity = (
        money(lost / contract.year_rules.tfr.accrual_divisor) if lost is not None else 0
    )
    return overtime + nights + supplementary_tfr(ctx) + home_work_tfr(ctx) + solidarity
