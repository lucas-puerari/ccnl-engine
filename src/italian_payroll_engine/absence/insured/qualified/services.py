"""The pay of the qualified worker an apprentice's injury is measured on."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.fund.solidarity.coverage.rules import covered_fund
from italian_payroll_engine.fund.solidarity.services import owed_rates

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["qualified_pay"]


def qualified_pay(ctx: RunContext, pay: MonthPay | None) -> MonthPay | None:
    """Return the month of the qualified worker, at the rate he contributes.

    Returns:
        ``pay`` on his chain (``RunContext.qualified_chain``); ``None`` when
        the CCNL compares the worker of the run with nobody.
    """
    if pay is None or ctx.qualified_chain is None:
        return None
    category = ctx.worker_category
    rates = resolve_rates(ctx.contract.year_rules, Permanent(), category)
    fund = owed_rates(covered_fund(ctx), Permanent(), category)
    rate = rates.employee_rate + (Decimal(0) if fund is None else fund[0])
    return replace(pay, chain=ctx.qualified_chain, employee_rate=rate)
