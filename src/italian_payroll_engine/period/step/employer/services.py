"""Employer charges the run accrues on its contribution base."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.inail.services import inail_premium
from italian_payroll_engine.period.step.services import RunEvents

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.step.services import RunAmounts

__all__ = ["run_employer_charges"]


def run_employer_charges(
    ctx: RunContext, events: RunEvents, run: RunAmounts
) -> RunEvents:
    """Add the INAIL premium of the run to its events.

    Returns:
        ``events`` with the item, entry, decision and issue of the premium:
        the premium accrued on a known rate, the decision that rules it out,
        or the issue of a rate nobody states.
    """
    base = run.inps_base(ctx.monthly_gross + events.totals.inps_base)
    premium = inail_premium(ctx, base)
    totals = events.totals
    return RunEvents(
        replace(
            totals,
            decisions=totals.decisions + premium.decisions,
            issues=totals.issues + premium.issues,
        ),
        events.items + premium.items,
        events.entries + premium.entries,
    )
