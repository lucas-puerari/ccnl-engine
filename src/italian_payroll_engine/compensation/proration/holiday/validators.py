"""Missing eligible holiday counts for workers whose holidays are paid apart."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def paid_holiday_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report an unknown count when the run pays its holidays apart.

    Returns:
        An incomplete missing-fact issue, or ``None`` when the count is stated
        (including zero) or this run cannot pay the holiday quota: that of a home
        worker is in a percentage.
    """
    basis = ctx.proration.hourly
    if (
        basis is None
        or basis.by_piece
        or not ctx.proration.posts_pay
        or ctx.request.paid_holiday_days is not None
    ):
        return None
    spec = ctx.contract.ccnl.parameters.hourly_pay
    if basis.by_hours and (spec is None or spec.holiday_hours is None):
        return None
    return CalculationIssue(
        code="paid_holiday_days_unknown",
        capability="base_salary",
        message=(
            "eligible paid holiday days are unknown: their pay is omitted; "
            "state paid_holiday_days, including zero when none are due"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="paid_holiday_days",
    )
