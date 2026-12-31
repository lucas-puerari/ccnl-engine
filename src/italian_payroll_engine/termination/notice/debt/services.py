"""The withholding of the indemnity a worker owes for leaving early.

It is the notice not worked, or the pay left to the term of a fixed-term
contract (:mod:`~italian_payroll_engine.termination.notice.fixed_term.debt.rules`).

The run withholds it after every other line, the personal withholdings
included, from the net pay they leave, the TFR settled in the run
included: the employer sets off its own credit on the final pay
(:mod:`~italian_payroll_engine.termination.notice.debt.rules`).  What the net does not
cover is reported, never carried: the employment has ended.
"""

from __future__ import annotations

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
from italian_payroll_engine.termination.notice.band.services import NOTICE
from italian_payroll_engine.termination.notice.debt.rules import WITHHELD
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["WorkerDebtPostings", "owed_by_worker", "withhold_worker_debt"]

_ZERO = Decimal(0)
_KIND = "employee_withholding_item"

type WorkerDebtPostings = tuple[
    tuple[PayItem, ...], tuple[LedgerEntry, ...], tuple[CalculationIssue, ...]
]


def owed_by_worker(decisions: Iterable[CalculationDecision]) -> Decimal:
    """Return the notice indemnity the run withholds from the worker.

    Returns:
        The amount of the notice decisions that withhold it, zero without.
    """
    return sum(
        (
            d.amount or _ZERO
            for d in decisions
            if d.capability == NOTICE and d.reason_code == WITHHELD
        ),
        _ZERO,
    )


def withhold_worker_debt(
    ctx: RunContext, entries: tuple[LedgerEntry, ...], debt: Decimal
) -> WorkerDebtPostings:
    """Withhold ``debt`` from the net pay ``entries`` leave.

    Returns:
        The withholding line and its entry when the net covers some of it,
        and a provisional issue of what it leaves owed.
    """
    if debt <= _ZERO:
        return (), (), ()
    amount = min(debt, max(run_net(entries), _ZERO))
    items: tuple[PayItem, ...] = ()
    posted: tuple[LedgerEntry, ...] = ()
    if amount:
        item_id = f"notice_worker_debt_{ctx.run_id}"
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
    left = debt - amount
    issues = (
        ()
        if not left
        else (
            CalculationIssue(
                code="notice_worker_debt_residual",
                capability=NOTICE,
                message=(
                    f"the worker owes {left} of the indemnity for the early end "
                    "that the final pay does not cover: recover it outside the "
                    "payroll"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.RULE,
            ),
        )
    )
    return items, posted, issues
