"""The months of commissions the closing state keeps, and the averages read."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.balance.competence.month.models import ClosedMonth
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.employment.fact.commission.rules import (
    averages_read,
    commission_issues,
)
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.commission.history.rules import (
    KEPT_MONTHS,
    averaged_months,
)
from ccnl_engine.variable_pay.commission.rules import paid_absence_commission
from ccnl_engine.variable_pay.commission.window.rules import (
    commission_worker,
    month_commissions,
    window_amount,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.period.context.services import RunContext

__all__ = ["average_decisions", "commission_months"]

#: Reason of an average the caller did not state.
AVERAGED_CODE = "averaged_on_closed_months"


def _perceived(ctx: RunContext) -> Decimal | None:
    """Return the commissions the regular run pays.

    Returns:
        The sales of the month and the averages of its days off; ``None`` when
        an average the run needs is unknown.
    """
    if commission_issues(ctx):
        return None
    request = ctx.request
    return month_commissions(request) + paid_absence_commission(
        ctx.contract.ccnl,
        request,
        ctx.contract.tctx.competence,
        request.days_without_commissions,
    )


def commission_months(ctx: RunContext) -> tuple[ClosedMonth, ...]:
    """Return the closed months of a worker paid by commission after the run.

    Returns:
        The last twelve, the month of a regular run included; the commissions
        another run pays join its month, when that is kept; empty for a worker
        not paid by commission.
    """
    request = ctx.request
    if not commission_worker(ctx.contract.ccnl, request):
        return ()
    kept = ctx.opening.accrual.closed_months
    first = date(request.period_id.year, request.period_id.month, 1)
    if ctx.run_kind is RunKind.REGULAR:
        month = ClosedMonth(first, commissions=_perceived(ctx))
        return (*kept, month)[-KEPT_MONTHS:]
    more = month_commissions(request)
    return tuple(
        replace(m, commissions=m.commissions + more)
        if m.month == first and m.commissions is not None
        else m
        for m in kept
    )


def average_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one decision per average the run took from the closed months.

    Returns:
        Its amount and its months; none for an average the caller states.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    decisions: list[CalculationDecision] = []
    for name, windows in averages_read(ctx).items():
        if getattr(request.commission, name, None) is not None:
            continue
        months = averaged_months(request, name)
        amount = window_amount(ccnl, request, windows[0])
        if not months or amount is None:
            continue
        decisions.append(
            CalculationDecision(
                capability="base_salary",
                status=CalculationStatus.FINAL,
                reason_code=AVERAGED_CODE,
                rule=f"{ccnl.meta.ccnl_id}:commission_pay",
                rule_version=str(ctx.contract.tctx.competence.year),
                inputs={
                    "average": name,
                    "first_month": f"{months[0]:%Y-%m}",
                    "last_month": f"{months[-1]:%Y-%m}",
                    "months": str(len(months)),
                },
                amount=amount,
            )
        )
    return tuple(decisions)
