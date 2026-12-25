"""The pay of the qualified worker an apprentice's injury is measured on."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.contribution.rate.rules import resolve_rates
from ccnl_engine.employment.inputs import Permanent

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.period.context.services import RunContext

__all__ = ["qualified_pay"]


def qualified_pay(ctx: RunContext, pay: MonthPay | None) -> MonthPay | None:
    """Return the month of the qualified worker, at the rate he contributes.

    Returns:
        ``pay`` on his chain (``RunContext.qualified_chain``); ``None`` when
        the CCNL compares the worker of the run with nobody.
    """
    if pay is None or ctx.qualified_chain is None:
        return None
    rates = resolve_rates(ctx.contract.year_rules, Permanent(), ctx.worker_category)
    return replace(pay, chain=ctx.qualified_chain, employee_rate=rates.employee_rate)
