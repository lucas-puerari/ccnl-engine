"""The TFR settlements of a run, once the TFR it accrues is known."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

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
) -> RunEvents:
    """Add the TFR settlements the engine computes to the events of the run.

    A settlement without a caller payout needs the TFR the run accrues, so
    it follows the amounts; it changes none of them (it is taxed apart).

    Returns:
        ``events`` with the items, entries, decisions and issues of the
        advances, the computed settlements and the termination charges.
    """
    tfr = run.amounts.tfr
    whole = tfr.to_pension_fund and not tfr.kept_amount
    quota = _NO_QUOTA if whole else tfr.kept_amount
    effect = pay_tfr(ctx, quota, run_to_pension_fund=whole)
    items = events.items + effect.items
    end = termination_charges(ctx, items, run.amounts.apart_inps, effect.rate)
    if not effect.decisions and not end.decisions and not end.issues:
        return events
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
    )
