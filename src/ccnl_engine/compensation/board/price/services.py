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

from ccnl_engine.compensation.board.price.handlers import BOARD_PRICE
from ccnl_engine.compensation.board.price.inputs import FEATURE
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.facade import EmployeeWithholdingItem
from ccnl_engine.pay_item.services import _make_entry, _require_resolution
from ccnl_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.decision.models import CalculationDecision
    from ccnl_engine.ledger.models import LedgerEntry
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["BoardPostings", "board_due", "withhold_board"]

_ZERO = Decimal(0)
_KIND = "employee_withholding_item"

type BoardPostings = tuple[
    tuple[PayItem, ...], tuple[LedgerEntry, ...], tuple[CalculationIssue, ...]
]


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
    if due <= _ZERO:
        return (), (), ()
    amount = min(due, max(run_net(entries), _ZERO))
    items: tuple[PayItem, ...] = ()
    posted: tuple[LedgerEntry, ...] = ()
    if amount:
        item_id = f"board_price_{ctx.run_id}"
        policy = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
        items = (
            EmployeeWithholdingItem(
                item_id=item_id,
                competence_period=ctx.cp,
                payment_date=ctx.request.payment_date,
                quantity=Decimal(1),
                amount=amount,
            ),
        )
        posted = (
            _make_entry(
                item_id,
                item_id,
                _KIND,
                ctx.cp,
                ctx.request.payment_date,
                AccountKind.PERSONAL_WITHHOLDINGS,
                amount,
                policy_id=policy.policy_id,
            ),
        )
    left = due - amount
    issues = (
        ()
        if not left
        else (
            CalculationIssue(
                code="board_price_residual",
                capability=FEATURE,
                message=(
                    f"the net pay does not cover {left} of the price of the "
                    "board taken: recover it outside the payroll"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.RULE,
            ),
        )
    )
    return items, posted, issues
