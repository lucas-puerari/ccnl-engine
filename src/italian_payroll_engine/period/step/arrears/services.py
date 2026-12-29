"""The separate tax of the arrears of a run, once its contributions are known."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.variable_pay.arrears.handlers import RATE_FACTS_UNKNOWN
from italian_payroll_engine.variable_pay.arrears.services import arrears_tax

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.step.services import RunAmounts, RunEvents

__all__ = ["run_arrears"]


def run_arrears(
    ctx: RunContext, events: RunEvents, run: RunAmounts
) -> tuple[RunEvents, RunAmounts]:
    """Withhold the separate tax on the arrears, net of their contributions.

    Returns:
        ``events`` with the entry and decision of each arrears, and ``run``
        with the employee INPS left to the other pay taxed apart, the notice
        indemnity.  An employer that is not a withholding agent withholds
        none, so the facts of the rate are not asked for.
    """
    totals, amounts = events.totals, run.amounts
    tax = arrears_tax(
        ctx, totals.apart_arrears, amounts.apart_inps, totals.apart_inps_base
    )
    left = replace(amounts, apart_inps=amounts.apart_inps - tax.inps)
    issues = totals.issues
    if not ctx.withholding_agent:
        issues = tuple(i for i in issues if i.code not in RATE_FACTS_UNKNOWN)
    taxed = replace(totals, decisions=totals.decisions + tax.decisions, issues=issues)
    return (
        replace(events, totals=taxed, entries=events.entries + tax.entries),
        replace(run, amounts=left),
    )
