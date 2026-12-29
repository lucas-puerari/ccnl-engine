"""Deduct the contractual fraction of a voucher's excess over the standard meal."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.personal_withholding.net.services import (
    NetDeduction,
    NetPostings,
    withhold_from_net,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext

_DEDUCTION = NetDeduction(
    "personal_withholdings",
    "meal_contribution",
    "meal_contribution_uncovered",
    "the worker's share of the meal voucher",
)


def _applies(ctx: RunContext) -> bool:
    """Check the clause and the monthly run.

    Returns:
        Whether this run can issue vouchers under a contribution rule.
    """
    return (
        ctx.contract.ccnl.parameters.meal_employee_contribution is not None
        and ctx.run_kind is RunKind.REGULAR
    )


def contribution_issue(ctx: RunContext) -> CalculationIssue | None:
    """Request unknown facts without withholding an invented amount.

    Returns:
        The first missing fact or none when complete or inapplicable.
    """
    if not _applies(ctx) or not ctx.request.meal_voucher_count:
        return None
    clause = ctx.contract.ccnl.parameters.meal_employee_contribution
    assert clause is not None
    section = (
        clause.provenance.location.section
        if clause.provenance.location is not None
        else "contract"
    )
    for name in ("meal_voucher_cost", "standard_meal_cost"):
        if getattr(ctx.request, name) is None:
            return CalculationIssue(
                code="meal_contribution_fact_unknown",
                capability="personal_withholdings",
                message=(f"state {name}, including zero when none is due ({section})"),
                status=CalculationStatus.INCOMPLETE,
                fact=name,
            )
    return None


def contribution_due(ctx: RunContext) -> Decimal:
    """Calculate the worker's share, never on a cheaper voucher.

    Returns:
        The share rounded per voucher before multiplication, favouring the worker.
    """
    if not _applies(ctx):
        return Decimal(0)
    clause = ctx.contract.ccnl.parameters.meal_employee_contribution
    assert clause is not None
    request = ctx.request
    if (
        not request.meal_voucher_count
        or request.meal_voucher_cost is None
        or request.standard_meal_cost is None
    ):
        return Decimal(0)
    excess = max(request.meal_voucher_cost - request.standard_meal_cost, Decimal(0))
    per_voucher = money(excess * clause.numerator / clause.denominator)
    return per_voucher * request.meal_voucher_count


def withhold_meal_contribution(
    ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
) -> NetPostings:
    """Withhold the amount from net without changing taxable gross.

    Returns:
        Deduction items and entries, plus any unpaid balance notice.
    """
    return withhold_from_net(ctx, entries, due, _DEDUCTION)


def contribution_decision(
    ctx: RunContext, entries: tuple[LedgerEntry, ...]
) -> tuple[CalculationDecision, ...]:
    """Trace the amount actually withheld.

    Returns:
        A decision for a positive posted amount, or none otherwise.
    """
    taken = sum(
        (e.amount for e in entries if e.entry_id.startswith("meal_contribution_")),
        Decimal(0),
    )
    if not taken:
        return ()
    clause = ctx.contract.ccnl.parameters.meal_employee_contribution
    assert clause is not None
    return (
        CalculationDecision(
            capability="personal_withholdings",
            status=CalculationStatus.FINAL,
            reason_code="meal_contribution_withheld",
            rule="parameters.meal_employee_contribution",
            rule_version=str(ctx.contract.tctx.competence.year),
            source=clause.provenance.location,
            inputs={
                "voucher_cost": str(ctx.request.meal_voucher_cost),
                "standard_cost": str(ctx.request.standard_meal_cost),
                "days": str(ctx.request.meal_voucher_count),
            },
            amount=taken,
        ),
    )
