"""The Cassa Edile accruals of a run, set once its withholdings are known."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.absence.services import (
    RunWithholdings,
    attribute_accruals,
)
from italian_payroll_engine.period.step.services import RunEvents

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.step.services import RunAmounts

__all__ = ["run_accruals"]


def run_accruals(ctx: RunContext, events: RunEvents, run: RunAmounts) -> RunEvents:
    """Set the accruals of a run without hours worked to their real amount.

    Returns:
        ``events`` with each accrual its decisions name at the gross
        percentage less its share of the contributions and of the IRPEF
        of the run
        (:mod:`~italian_payroll_engine.compensation.hourly.absence.services`).
        The IRPEF is that of the period: the IRPEF an earlier run carried
        unwithheld into it is not a tax on the accrual.
    """
    totals, amounts = events.totals, run.amounts
    done = attribute_accruals(
        totals.decisions,
        events.items,
        events.entries,
        RunWithholdings(
            contribution_base=run.inps_base(ctx.monthly_gross + totals.inps_base),
            employee_contributions=amounts.inps_employee,
            taxable=amounts.period_taxable,
            irpef=amounts.period_irpef - ctx.opening.cash.shortfall.irpef,
        ),
    )
    return RunEvents(
        replace(totals, decisions=done.decisions), done.items, done.entries
    )
