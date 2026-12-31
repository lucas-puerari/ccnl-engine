"""The TFR settlements of a run, once the TFR it accrues is known."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.period.step.arrears.services import run_arrears
from italian_payroll_engine.period.step.services import RunEvents
from italian_payroll_engine.severance.advance.services import pay_tfr
from italian_payroll_engine.termination.services import termination_charges

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.step.services import RunAmounts

__all__ = ["run_tfr_settlement"]

_NO_QUOTA = Decimal(0)


def run_tfr_settlement(
    ctx: RunContext, events: RunEvents, run: RunAmounts
) -> tuple[RunEvents, RunAmounts]:
    """Settle TFR and use its rate for related payments in the same run.

    Price the TFR after accrual. Tax arrears and awards before notice so
    their share of employee contributions is removed from the notice share.

    Returns:
        ``events`` with the separate tax of arrears and the postings and
        decisions for advances, settlements and termination charges, plus
        ``run`` with the contribution share used for arrears removed.
    """
    tfr = run.amounts.tfr
    whole = tfr.to_pension_fund and not tfr.kept_amount
    quota = _NO_QUOTA if whole else tfr.kept_amount
    effect = pay_tfr(ctx, quota, run_to_pension_fund=whole)
    events, run = run_arrears(ctx, events, run, effect.rate)
    items = events.items + effect.items
    end = termination_charges(ctx, items, run.amounts.apart_inps, effect.rate)
    if not effect.decisions and not end.decisions and not end.issues:
        return events, run
    totals = events.totals
    return RunEvents(
        replace(
            totals,
            decisions=totals.decisions + effect.decisions + end.decisions,
            issues=totals.issues + effect.issues + end.issues,
            tfr_advances=effect.advances,
        ),
        items + end.items,
        events.entries + effect.entries + end.entries,
    ), run
