"""A deduction the run takes from the net pay its other lines leave.

The price of the board a worker took and the union dues of a signed
delegation are not pay: they lower no taxable base and no net the law
measures a garnishment on, so the run takes them last.  The net covers
what it can; what it leaves is reported, not carried to the next run.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import EmployeeWithholdingItem
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["NetDeduction", "NetPostings", "withhold_from_net", "withhold_in_turn"]

_ZERO = Decimal(0)
_KIND = "employee_withholding_item"

type NetPostings = tuple[
    tuple[PayItem, ...], tuple[LedgerEntry, ...], tuple[CalculationIssue, ...]
]
type Withhold = Callable[[RunContext, tuple[LedgerEntry, ...], Decimal], NetPostings]


@dataclass(frozen=True, slots=True)
class NetDeduction:
    """What a deduction from the net pay is, for its line and its issue.

    Attributes:
        capability: Capability the deduction is posted under.
        item_prefix: Prefix of the id of its line, before the run id.
        residual_code: Code of the issue of the part the net does not cover.
        what: What the deduction is, in the message of that issue.
    """

    capability: str
    item_prefix: str
    residual_code: str
    what: str


def withhold_from_net(
    ctx: RunContext,
    entries: tuple[LedgerEntry, ...],
    due: Decimal,
    deduction: NetDeduction,
) -> NetPostings:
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
        item_id = f"{deduction.item_prefix}_{ctx.run_id}"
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
                code=deduction.residual_code,
                capability=deduction.capability,
                message=(
                    f"the net pay does not cover {left} of {deduction.what}: "
                    "recover it outside the payroll"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.RULE,
            ),
        )
    )
    return items, posted, issues


def withhold_in_turn(
    ctx: RunContext,
    entries: tuple[LedgerEntry, ...],
    dues: Iterable[tuple[Withhold, Decimal]],
) -> NetPostings:
    """Withhold each due in order, each from the net the earlier ones leave.

    Returns:
        The lines, the entries and the issues of every withholding, in order.
    """
    items: tuple[PayItem, ...] = ()
    posted: tuple[LedgerEntry, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()
    for withhold, due in dues:
        lines, taken, left = withhold(ctx, entries + posted, due)
        items, posted, issues = items + lines, posted + taken, issues + left
    return items, posted, issues
