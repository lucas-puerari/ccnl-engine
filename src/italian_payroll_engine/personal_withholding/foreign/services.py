"""Withhold a declared monthly component from net pay without reducing pension pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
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
    "base_salary",
    "foreign_salary_deduction",
    "foreign_salary_uncovered",
    "the overseas salary deduction",
)


def _applies(ctx: RunContext) -> bool:
    """Whether the contract and run permit a monthly overseas deduction.

    Returns:
        Whether a contractual deduction applies to this run.
    """
    return (
        ctx.contract.ccnl.parameters.foreign_iis_deduction is not None
        and ctx.request.foreign_service
        and ctx.run_kind is RunKind.REGULAR
    )


def foreign_salary_issue(ctx: RunContext) -> CalculationIssue | None:
    """Request the historic monthly amount only if the clause applies.

    Returns:
        A missing-fact notice, or none when inapplicable or stated.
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


def withhold_foreign_salary(
    ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
) -> NetPostings:
    """Withhold from net, leaving the full gross in the pension base.

    Returns:
        The net deduction and any uncovered amount.
    """
    if not _applies(ctx):
        return (), (), ()
    return withhold_from_net(ctx, entries, due, _DEDUCTION)


def foreign_salary_decision(
    ctx: RunContext, entries: tuple[LedgerEntry, ...]
) -> tuple[CalculationDecision, ...]:
    """Trace the amount actually withheld, citing the contractual source.

    Returns:
        One decision for a posted amount, or none if no amount was posted.
    """
    taken = sum(
        (
            e.amount
            for e in entries
            if e.entry_id.startswith("foreign_salary_deduction_")
        ),
        Decimal(0),
    )
    if not taken:
        return ()
    rule = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert rule is not None
    return (
        CalculationDecision(
            capability="personal_withholdings",
            status=CalculationStatus.FINAL,
            reason_code="foreign_salary_withheld",
            rule="parameters.foreign_iis_deduction",
            rule_version=str(ctx.contract.tctx.competence.year),
            source=rule.location,
            inputs={"historic_monthly_amount": str(ctx.request.foreign_iis_monthly)},
            amount=taken,
        ),
    )


def foreign_salary_due(ctx: RunContext) -> Decimal:
    """Read the declared monthly amount.

    Returns:
        The historic amount or zero when it is not known.
    """
    return ctx.request.foreign_iis_monthly or Decimal(0)
