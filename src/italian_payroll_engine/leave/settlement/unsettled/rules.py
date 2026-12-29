"""What the run says of the leave it does not settle."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.leave.settlement.models import (
    PERMIT_DEADLINE,
    TERMINATION_RESIDUAL_LEAVE,
)
from italian_payroll_engine.leave.settlement.rules import (
    EXCESS_NOT_STATED,
    TAKEN_BEYOND_ACCRUAL,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.leave.types import LeaveBucket

__all__ = [
    "HOURLY_ELEMENTS_UNKNOWN",
    "LEAVE_HISTORY_UNKNOWN",
    "bucket_issues",
    "whole_issues",
]

_TWELVE = Decimal(12)
_CENT = Decimal("0.01")

#: Issue of a closing run whose imported balances miss the leave.
LEAVE_HISTORY_UNKNOWN = CalculationIssue(
    code="leave_history_unknown",
    message=(
        "the opening balances were imported without the leave balances of the "
        "previous provider: the residual leave of the employment is not known "
        "and is not paid; state OpeningBalances.leave_balances"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="leave_balances",
    capability=TERMINATION_RESIDUAL_LEAVE,
)


HOURLY_ELEMENTS_UNKNOWN = CalculationIssue(
    code="missing_fact",
    message="state hourly_pay_elements (zero if none) to value the expiring permits",
    status=CalculationStatus.INCOMPLETE,
    fact="hourly_pay_elements",
    capability=PERMIT_DEADLINE,
)


#: Issue of ferie taken in excess the employer may, but need not, withhold.
EXCESS_RECOVERY_UNKNOWN = CalculationIssue(
    code="missing_fact",
    message=(
        "the ferie taken exceed those accrued and the CCNL lets the employer "
        "withhold the days in excess at the end of the employment: state "
        "EmploymentPeriod.recover_excess_ferie; until then the ferie are left "
        "out and the other leave is settled"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="recover_excess_ferie",
    capability=TERMINATION_RESIDUAL_LEAVE,
)


def whole_issues(reason: str) -> tuple[CalculationIssue, ...]:
    """Return the missing-fact issue of a settlement blocked whole.

    Returns:
        The known issue for the reason, or no issue for other reasons.
    """
    known = (LEAVE_HISTORY_UNKNOWN, HOURLY_ELEMENTS_UNKNOWN)
    return tuple(issue for issue in known if issue.code == reason)


def bucket_issues(
    faults: Mapping[LeaveBucket, str],
    residuals: Mapping[LeaveBucket, Decimal],
    capability: str,
) -> tuple[CalculationIssue, ...]:
    """Return one blocker for each bucket left out of the settlement.

    Returns:
        The issues, each with the bucket, its days or hours and why they are
        left out, in the order of the buckets.
    """
    return tuple(
        EXCESS_RECOVERY_UNKNOWN
        if reason == EXCESS_NOT_STATED
        else _left_out(bucket, residuals[bucket], reason, capability)
        for bucket, reason in faults.items()
    )


def _left_out(
    bucket: LeaveBucket, twelfths: Decimal, reason: str, capability: str
) -> CalculationIssue:
    """Return the blocker of a ``bucket`` that cannot be settled.

    Returns:
        A condition of the account for the leave taken beyond the accrual, a
        missing rule for a residual without a basis.
    """
    quantity = (
        f"{(abs(twelfths) / _TWELVE).quantize(_CENT, ROUND_HALF_UP)} {bucket.unit}"
    )
    beyond = reason == TAKEN_BEYOND_ACCRUAL
    why = (
        "taken beyond the accrual, and no clause read lets the employer "
        "withhold them: they are left out, neither withheld nor set off "
        "against the leave of the other buckets; check the balance"
        if beyond
        else "left, and the CCNL read gives no basis to value them: they are "
        "left out and not paid; pay them outside the engine"
    )
    return CalculationIssue(
        code=reason,
        message=f"{bucket}: {quantity} {why}",
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.CONDITION if beyond else IssueCause.RULE,
        capability=capability,
    )
