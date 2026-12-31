"""How far the pay of the last 31 December is from the pay of the run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity.rules import (
    indemnity_allowances,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.chain.services import base_chain

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["bank_pay_change", "year_end_pay_change"]


def _monthly(ctx: RunContext, contract: RunContract) -> Decimal:
    """Return the monthly pay of the request under ``contract``.

    Returns:
        Minimum, seniority and fixed allowances of a whole month.
    """
    chain, _ = base_chain(ctx.request, contract, ctx.worker_category)
    return chain.base + chain.seniority + indemnity_allowances(chain)


def year_end_pay_change(ctx: RunContext, year: int) -> Decimal:
    """Return the December pay difference for a carried balance of ``year``.

    Returns:
        The change in contractual pay and seniority from that December to
        the run, retaining the employee's currently stated individual facts.
    """
    contract = ctx.contract
    then = replace(contract.tctx, competence=date(year, 12, 31))
    return _monthly(ctx, replace(contract, tctx=then)) - _monthly(ctx, contract)


def bank_pay_change(ctx: RunContext) -> Decimal:
    """Return what to add to the monthly pay that prices the banked hours.

    The hours carried into the next year are worth the pay of 31 December of
    their year when the CCNL says so
    (:attr:`~italian_payroll_engine.leave.bank.models.OvertimeBank.year_end_pay`).  The
    level and the facts of the request are those of the run: only the amounts
    of the CCNL and the increments matured go back to that day.

    Returns:
        The monthly pay of the last 31 December less the one of the run, zero
        without hours carried into the year or for a bank paid at the current
        pay.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.leave_rules
    bank = None if rules is None else rules.banked_overtime
    contract = ctx.contract
    year = contract.tctx.competence.year
    carried = any(
        balance.bucket is LeaveBucket.BANCA_ORE and balance.year < year
        for balance in ctx.opening.accrual.leave.unsettled()
    )
    if bank is None or not bank.year_end_pay or not carried:
        return Decimal(0)
    return year_end_pay_change(ctx, year - 1)
