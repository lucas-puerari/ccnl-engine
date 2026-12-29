"""The notice of leave paid without the hours it matured at.

A balance imported without them is worth the pay in force.  It matters only
for a worker whose hours are, or were, not the full ones: another payslip has
no notice.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.leave.hours.services import day_ratio

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["LEAVE_HOURS_UNSTATED", "hours_notice"]

#: Code of the notice.
LEAVE_HOURS_UNSTATED = "leave_hours_unstated"


def _hours_matter(request: PeriodCalculationRequest) -> bool:
    """Return whether the worker is, or was, not at full time.

    Returns:
        ``True`` for a part-time worker, a part-time stretch of the month and a
        state with ratei that matured at fewer hours.
    """
    windows = request.opening_state.accrual.extra_month_windows
    return (
        part_time_ratio(request) is not None
        or any(day_ratio(request, s.starts_on) < 1 for s in request.month_segments)
        or any(
            w.weighted is not None and w.weighted < w.matured - w.unweighted
            for w in windows
        )
    )


def _paid(before: LeaveBalance, account: LeaveAccount) -> bool:
    after = account.balance(before.bucket, before.year)
    return (
        before.hours_twelfths is None
        and before.bucket.unit == "days"
        and before.residual_twelfths > 0
        and (after.settled or after.taken_twelfths > before.taken_twelfths)
    )


def hours_notice(
    request: PeriodCalculationRequest, before: LeaveAccount, after: LeaveAccount
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the leave the run paid without its hours.

    Args:
        request: The period request.
        before: The leave account once the month has accrued.
        after: The account the run closes with.

    Returns:
        One notice that does not block, naming the balances; nothing when none
        was taken or paid, or for a worker always at full time.
    """
    paid = [b for b in before.unsettled() if _paid(b, after)]
    if not paid or not _hours_matter(request):
        return ()
    named = ", ".join(f"{b.bucket} {b.year}" for b in paid)
    return (
        CalculationIssue(
            code=LEAVE_HOURS_UNSTATED,
            message=(
                f"the balance of {named} does not say at which hours its days "
                "matured: they are worth the pay in force; state "
                "LeaveBalance.hours_twelfths if the hours were others"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="leave",
            blocks=False,
        ),
    )
