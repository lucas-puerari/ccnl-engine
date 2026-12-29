"""The withholding of a disciplinary fine from the net pay of the run.

The fine is a sanction on pay already earned, not a reduction of pay: it
lowers no taxable base, no INPS base and no net the law measures a
garnishment on, so the run takes it after the personal withholdings, the
notice debt and the price of the board, before the union dues.  What the
net does not cover is reported, not carried.  No circular of the Agenzia
delle Entrate states the tax treatment; this is the common payroll
reading the maintainer chose.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.personal_withholding.fine.handlers import FINE_WITHHELD
from italian_payroll_engine.personal_withholding.fine.inputs import FEATURE
from italian_payroll_engine.personal_withholding.net.services import (
    NetDeduction,
    NetPostings,
    withhold_from_net,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["fine_due", "withhold_fine"]

_ZERO = Decimal(0)
_FINE = NetDeduction(
    FEATURE, "disciplinary_fine", "disciplinary_fine_residual", "the fine"
)


def fine_due(decisions: Iterable[CalculationDecision]) -> Decimal:
    """Return the fines the run withholds.

    Returns:
        The amount of the ``disciplinary_fine`` decisions, zero without.
    """
    return sum(
        (
            d.amount or _ZERO
            for d in decisions
            if d.capability == FEATURE and d.reason_code == FINE_WITHHELD
        ),
        _ZERO,
    )


def withhold_fine(
    ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
) -> NetPostings:
    """Withhold ``due`` from the net pay ``entries`` leave.

    Returns:
        The withholding line and its entry when the net covers some of it,
        and a provisional issue of what it leaves unpaid.
    """
    return withhold_from_net(ctx, entries, due, _FINE)
