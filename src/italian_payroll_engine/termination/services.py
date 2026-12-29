"""What the run that closes an employment owes after its amounts.

The separate tax of the notice indemnity, at the rate of the TFR the run
settles, the interest of a TFR paid late, and the NASpI
contribution of the end of the employment.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.severance.settlement.interest.services import late_interest
from italian_payroll_engine.termination.naspi.services import naspi_dismissal
from italian_payroll_engine.termination.notice.settlement.services import notice_tax

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["TerminationCharges", "termination_charges"]


@dataclass(frozen=True)
class TerminationCharges:
    """The notice tax, the TFR interest and the NASpI contribution."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()


def termination_charges(
    ctx: RunContext,
    items: tuple[PayItem, ...],
    apart_inps: Decimal,
    settled_rate: Decimal | None,
) -> TerminationCharges:
    """Return the notice tax, the TFR interest and the NASpI contribution.

    Args:
        ctx: Context of the run.
        items: Pay items of the run's events and of the TFR it settles.
        apart_inps: Employee INPS of the pay taxed apart.
        settled_rate: Rate the computed TFR settlement taxed with.

    Returns:
        Their items, entries, decisions and issues.
    """
    notice = notice_tax(ctx, items, apart_inps, settled_rate)
    naspi = naspi_dismissal(ctx)
    interest = late_interest(ctx, items, settled_rate)
    return TerminationCharges(
        items=naspi.items + interest.items,
        entries=notice.entries + naspi.entries + interest.entries,
        decisions=notice.decisions + naspi.decisions + interest.decisions,
        issues=notice.issues + naspi.issues + interest.issues,
    )
