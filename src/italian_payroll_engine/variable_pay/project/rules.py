"""Limit explicitly designated project bonuses to an annual tabular-pay share."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.inputs import BonusEvent

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext


def _project_events(ctx: RunContext) -> tuple[BonusEvent, ...]:
    """Find events designated for the cap when the contract has one.

    Returns:
        The designated bonus events in this run.
    """
    if ctx.contract.ccnl.parameters.project_pay_cap is None:
        return ()
    return tuple(
        event
        for event in ctx.request.events
        if isinstance(event, BonusEvent) and event.project_pay
    )


def _annual_tabular(ctx: RunContext) -> Decimal:
    """Use twelve table months at the run date, scaled by contracted hours.

    Returns:
        Annual table salary excluding seniority and allowances.
    """
    monthly = ctx.contract.level.base_salary.value_at(ctx.contract.tctx.competence)
    return monthly * 12 * (part_time_ratio(ctx.request) or Decimal(1))


def project_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report missing facts or the part of project pay exceeding the cap.

    Returns:
        One actionable issue, or none when this run has no gap.
    """
    events = _project_events(ctx)
    if not events:
        return None
    cap = ctx.contract.ccnl.parameters.project_pay_cap
    assert cap is not None
    source = cap.provenance.location
    section = source.section if source is not None else "contract"
    request = ctx.request
    if request.project_paid_ytd is None:
        return CalculationIssue(
            code="project_cap_fact_unknown",
            capability="base_salary",
            message=f"state project_paid_ytd for the annual cap ({section})",
            status=CalculationStatus.INCOMPLETE,
            fact="project_paid_ytd",
        )
    requested = sum((event.amount for event in events), Decimal(0))
    allowed = max(
        money(_annual_tabular(ctx) * cap.share) - request.project_paid_ytd,
        Decimal(0),
    )
    if requested <= allowed:
        return None
    return CalculationIssue(
        code="project_pay_above_cap",
        capability="base_salary",
        message=(
            f"{money(requested - allowed)} of the proposed project pay exceeds "
            f"the annual cap and is not paid ({section})"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
    )


def capped_project_events(ctx: RunContext) -> tuple[WorkEvent, ...]:
    """Reduce designated events in order, preserving unrelated bonuses.

    Returns:
        The payable events; absent facts leave project events unpaid.
    """
    events = _project_events(ctx)
    if not events:
        return ctx.request.events
    request = ctx.request
    cap = ctx.contract.ccnl.parameters.project_pay_cap
    assert cap is not None
    remaining = (
        max(
            money(_annual_tabular(ctx) * cap.share) - request.project_paid_ytd,
            Decimal(0),
        )
        if request.project_paid_ytd is not None
        else Decimal(0)
    )
    payable: list[WorkEvent] = []
    for event in request.events:
        if not isinstance(event, BonusEvent) or not event.project_pay:
            payable.append(event)
            continue
        amount = min(event.amount, remaining)
        remaining -= amount
        if amount:
            payable.append(replace(event, amount=amount))
    return tuple(payable)
