"""Notice of ferie paid without its accrual ratio after a stated change."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.full_time.rules import hours_changes
from italian_payroll_engine.leave.hours.rules import hours_lots, split_hours
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["LEAVE_HOURS_UNSTATED", "hours_notice"]

LEAVE_HOURS_UNSTATED = "leave_hours_unstated"


def _unknown_paid(before: LeaveBalance, after: LeaveBalance) -> bool:
    """Return whether the run took or settled any unweighted days.

    Returns:
        Whether a debited or settled portion has an unknown ratio.
    """
    lots = hours_lots(before)
    if not after.settled:
        lots, _ = split_hours(lots, after.taken_twelfths - before.taken_twelfths)
    return any(ratio is None for _, ratio in lots)


def hours_notice(
    request: PeriodCalculationRequest, before: LeaveAccount, after: LeaveAccount
) -> tuple[CalculationIssue, ...]:
    """Report unweighted ferie used after declared changes.

    Returns:
        A non-blocking notice if any such days are paid; otherwise empty.
    """
    changed = bool(hours_changes(request))
    paid = [
        str(b.year)
        for b in before.unsettled()
        if b.bucket is LeaveBucket.FERIE
        and (changed or b.hours_changed)
        and _unknown_paid(b, after.balance(b.bucket, b.year))
    ]
    if not paid:
        return ()
    return (
        CalculationIssue(
            code=LEAVE_HOURS_UNSTATED,
            message=(
                f"ferie {', '.join(paid)} paid without its accrual working time; "
                "state LeaveBalance.hours_lots for the days at other hours"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="leave",
            blocks=False,
        ),
    )
