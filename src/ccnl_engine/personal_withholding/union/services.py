"""The union dues of one run: the share of the base salary it withholds.

A worker who signed a delegation (``Employment.union_dues_from``) pays, on
each payment the CCNL names
(:class:`~ccnl_engine.personal_withholding.union.models.UnionDues`), its
share of the base salary the run pays, valued at the reference date of the
CCNL: the monthly payslip, and the tredicesima and quattordicesima runs
when the CCNL counts 13 or 14 payments.  A run before the first month of
the delegation, an adjustment run, the extra months a termination settles
and a CCNL that sets no dues withhold nothing.  The run takes the dues
last, after the price of the board, from the net pay the other lines
leave (:mod:`~ccnl_engine.personal_withholding.net.services`).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.pay_item.models import BaseSalaryEarning, FixedAllowanceEarning
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.personal_withholding.net.services import (
    NetDeduction,
    withhold_from_net,
)
from ccnl_engine.personal_withholding.union.models import UnionDuesReference
from ccnl_engine.run.types import RunKind

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.ledger.models import LedgerEntry
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["FEATURE", "UnionDuesPostings", "post_union_dues", "union_dues_due"]

#: Capability the dues are decided and posted under.
FEATURE = "union_dues"

_ZERO = Decimal(0)
#: Reason of the decision that withholds the dues.
UNION_DUES = "union_dues_withheld"
_DEDUCTION = NetDeduction(
    FEATURE, "union_dues", "union_dues_residual", "the union dues"
)
#: The fewest payments that bear the dues on an extra-month run.
_PAYMENTS_OF: dict[RunKind, int] = {
    RunKind.REGULAR: 12,
    RunKind.TERMINATION: 12,
    RunKind.THIRTEENTH: 13,
    RunKind.FOURTEENTH: 14,
}

type UnionDuesPostings = tuple[
    tuple[PayItem, ...],
    tuple[LedgerEntry, ...],
    tuple[CalculationIssue, ...],
    tuple[CalculationDecision, ...],
]


def _table(ctx: RunContext, day: date) -> Decimal:
    period = ctx.contract.level.base_salary.period_at(day)
    return _ZERO if period is None or period.value is None else Decimal(period.value)


def union_dues_due(ctx: RunContext, items: Iterable[PayItem]) -> Decimal:
    """Return the union dues the run withholds.

    Returns:
        The rate of the CCNL times the base salary the run pays, valued at
        the reference date, and the allowances the rule names, or times the
        whole monthly pay, rounded to
        the cent; zero without a delegation
        in force, a rule of the CCNL or a payment that bears the dues.
    """
    rules = ctx.contract.ccnl.work_rules
    dues = None if rules is None else rules.union_dues
    start = ctx.request.union_dues_from
    day = ctx.contract.tctx.competence
    if (
        dues is None
        or start is None
        or (day.year, day.month)
        < (
            start.year,
            start.month,
        )
    ):
        return _ZERO
    needed = _PAYMENTS_OF.get(ctx.run_kind)
    rate = dues.rate.period_at(day)
    if needed is None or needed > dues.payments or rate is None or rate.value is None:
        return _ZERO
    if dues.whole_pay:
        return money(Decimal(rate.value) * ctx.monthly_gross)
    now = _table(ctx, day)
    on = date(day.year, 1, 1) if dues.reference is UnionDuesReference.JANUARY else day
    paid = sum((i.amount for i in items if isinstance(i, BaseSalaryEarning)), _ZERO)
    extra = sum(
        (
            i.amount
            for i in items
            if isinstance(i, FixedAllowanceEarning)
            and i.allowance_code in dues.allowances
        ),
        _ZERO,
    )
    base = (paid * _table(ctx, on) / now if now else _ZERO) + extra
    return money(Decimal(rate.value) * base)


def post_union_dues(
    ctx: RunContext, items: Iterable[PayItem], entries: tuple[LedgerEntry, ...]
) -> UnionDuesPostings:
    """Withhold the union dues of the run from the net pay ``entries`` leave.

    Returns:
        The withholding line, its entry, the issue of what the net does not
        cover and the decision of the dues; all empty when none is due.
    """
    due = union_dues_due(ctx, items)
    if not due:
        return (), (), (), ()
    lines, posted, issues = withhold_from_net(ctx, entries, due, _DEDUCTION)
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=UNION_DUES,
        rule=f"{ctx.contract.ccnl.meta.ccnl_id}:work_rules.union_dues",
        rule_version=str(ctx.contract.tctx.competence.year),
        amount=due,
    )
    return lines, posted, issues, (decision,)
