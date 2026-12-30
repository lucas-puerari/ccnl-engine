"""Notice of leave paid without its accrual working time."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    part_time_ratio,
)
from italian_payroll_engine.leave.hours.rules import hours_lots, split_hours
from italian_payroll_engine.leave.hours.services import day_ratio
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


def _hours_matter(request: PeriodCalculationRequest) -> bool:
    """Check current stretches and extra-month accrual for part-time work.

    Returns:
        Whether the current or historical hours can matter to the paid days.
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


def hours_notice(
    request: PeriodCalculationRequest,
    before: LeaveAccount,
    after: LeaveAccount,
    *,
    period_hours: bool = False,
) -> tuple[CalculationIssue, ...]:
    """Report unknown paid days under a clause or after declared changes.

    Returns:
        A non-blocking notice if any such days are paid; otherwise empty.
    """
    changed = _hours_matter(request) if period_hours else bool(hours_changes(request))
    paid = [
        b
        for b in before.unsettled()
        if (b.bucket.unit == "days" if period_hours else b.bucket is LeaveBucket.FERIE)
        and (changed or (not period_hours and b.hours_changed))
        and _unknown_paid(b, after.balance(b.bucket, b.year))
    ]
    if not paid:
        return ()
    if period_hours:
        named = ", ".join(f"{b.bucket} {b.year}" for b in paid)
        message = (
            f"the balance of {named} does not say at which hours its days "
            "matured: they are worth the pay in force; state "
            "LeaveBalance.hours_twelfths if the hours were others"
        )
    else:
        years = ", ".join(str(b.year) for b in paid)
        message = (
            f"ferie {years} paid without its accrual working time; "
            "state LeaveBalance.hours_lots for the days at other hours"
        )
    return (
        CalculationIssue(
            code=LEAVE_HOURS_UNSTATED,
            message=message,
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="leave",
            blocks=False,
        ),
    )
