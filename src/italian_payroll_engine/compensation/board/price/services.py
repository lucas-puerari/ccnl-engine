"""The withholding of the price of the board a worker took.

The run withholds it after every other line, the personal withholdings and
a resigning worker's notice debt included, from the net pay they leave:
the price is not pay (Turismo Allegato 1 lett. e, FIPE Allegato C c. 3:
"non è valutabile ai fini contrattuali ed assicurativi"), so it lowers no
taxable base and no net the law measures a garnishment on.  What the net
does not cover is reported, not carried.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.board.price.handlers import BOARD_PRICE
from italian_payroll_engine.compensation.board.price.inputs import FEATURE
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

__all__ = ["BoardPostings", "board_due", "withhold_board"]

_ZERO = Decimal(0)
_BOARD = NetDeduction(
    FEATURE, "board_price", "board_price_residual", "the price of the board taken"
)

type BoardPostings = NetPostings


def board_due(decisions: Iterable[CalculationDecision]) -> Decimal:
    """Return the price of the board the run withholds.

    Returns:
        The amount of the ``board_price`` decisions, zero without.
    """
    return sum(
        (
            d.amount or _ZERO
            for d in decisions
            if d.capability == FEATURE and d.reason_code == BOARD_PRICE
        ),
        _ZERO,
    )


def withhold_board(
    ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
) -> BoardPostings:
    """Withhold ``due`` from the net pay ``entries`` leave.

    Returns:
        The withholding line and its entry when the net covers some of it,
        and a provisional issue of what it leaves unpaid.
    """
    return withhold_from_net(ctx, entries, due, _BOARD)
