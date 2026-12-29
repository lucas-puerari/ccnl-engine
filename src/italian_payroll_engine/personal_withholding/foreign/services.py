"""Reduce cash salary for a historic component while preserving pension and TFR."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext


def _applies(ctx: RunContext) -> bool:
    """Check whether this regular run has the contractual overseas clause.

    Returns:
        Whether the reduction applies.
    """
    return (
        ctx.contract.ccnl.parameters.foreign_iis_deduction is not None
        and ctx.request.foreign_service
        and ctx.run_kind is RunKind.REGULAR
    )


def foreign_salary_issue(ctx: RunContext) -> CalculationIssue | None:
    """Request the historic monthly amount only if the clause applies.

    Returns:
        A missing-fact issue or none.
    """
    if not _applies(ctx) or ctx.request.foreign_iis_monthly is not None:
        return None
    rule = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert rule is not None
    source = rule.location
    return CalculationIssue(
        code="foreign_iis_unknown",
        capability="base_salary",
        message=(
            "state foreign_iis_monthly, the historic personal monthly amount "
            f"({source.section if source is not None else 'contract'})"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="foreign_iis_monthly",
    )


def foreign_salary_due(ctx: RunContext) -> Decimal:
    """Read the declared reduction only for an applicable regular run.

    Returns:
        The amount not paid, or zero.
    """
    return (
        (ctx.request.foreign_iis_monthly or Decimal(0)) if _applies(ctx) else Decimal(0)
    )


def reduce_foreign_salary(
    ctx: RunContext, totals: _EventTotals
) -> tuple[RunContext, _EventTotals]:
    """Remove unpaid salary from cash and IRPEF, retain it for INPS and TFR.

    The salary chain is the cash and taxable pay. The two event-base offsets
    restore the unpaid component only in the pension and severance bases.

    Returns:
        Adjusted context and totals, or the unchanged pair.
    """
    due = foreign_salary_due(ctx)
    if not due:
        return ctx, totals
    chain = replace(ctx.chain, base=ctx.chain.base - due)
    return (
        replace(ctx, chain=chain),
        replace(
            totals, inps_base=totals.inps_base + due, tfr_base=totals.tfr_base + due
        ),
    )


def foreign_salary_decision(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Trace the salary reduction against its contractual provenance.

    Returns:
        The reduction decision, or no decision without a reduction.
    """
    due = foreign_salary_due(ctx)
    if not due:
        return ()
    rule = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert rule is not None
    return (
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.FINAL,
            reason_code="foreign_salary_reduced",
            rule="parameters.foreign_iis_deduction",
            rule_version=str(ctx.contract.tctx.competence.year),
            source=rule.location,
            inputs={"historic_monthly_amount": str(ctx.request.foreign_iis_monthly)},
            amount=due,
        ),
    )
