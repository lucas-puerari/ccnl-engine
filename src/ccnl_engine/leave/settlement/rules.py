"""What a residual of leave is valued at, and whether an excess is recovered."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.leave.models import LeaveTermination
from ccnl_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.leave.settlement.models import SettlementTerms

__all__ = ["EXCESS_NOT_STATED", "basis_of", "excess_reason", "quota_of", "unvalued"]

_ZERO = Decimal(0)
#: Reason of ferie taken in excess whose recovery the employer did not state.
EXCESS_NOT_STATED = "excess_recovery_not_stated"


def basis_of(rules: LeaveRules, terms: SettlementTerms) -> LeaveTermination | None:
    """Return the basis the residual is valued at.

    Returns:
        The termination basis, or hourly permits only at an hourly deadline.
    """
    deadline = terms.deadline
    if deadline is not None and deadline.permits_hourly:
        return LeaveTermination(permits_hourly=True)
    return rules.termination


def unvalued(
    basis: LeaveTermination,
    rules: LeaveRules,
    residuals: dict[LeaveBucket, Decimal],
    terms: SettlementTerms,
) -> str | None:
    """Return why a residual left has no basis to be valued at.

    Returns:
        The reason code, ``None`` when every residual has a basis.
    """
    daily = {p.bucket for p in rules.permits if p.day_hours is not None}
    if basis.ferie_divisor is None and any(
        v > _ZERO for b, v in residuals.items() if b in daily or b.unit == "days"
    ):
        return "termination_basis_not_sourced"
    hourly = any(
        b.unit == "hours" and b not in daily and v > _ZERO for b, v in residuals.items()
    )
    if hourly and (not basis.permits_hourly or terms.hourly_divisor is None):
        return "permit_basis_not_sourced"
    return None


def quota_of(
    bucket: LeaveBucket, rules: LeaveRules, terms: SettlementTerms
) -> tuple[Decimal, Decimal]:
    """Return the divisor of one day or hour of ``bucket``, and the pay divided.

    Returns:
        ``(divisor, pay)``: the ferie divisor of the monthly pay, the ferie
        daily extra added, for the buckets in days; for a permit counted
        in hours, of the full-time monthly pay, the ferie divisor times the
        hours of a day of a bucket paid by the day, else the hourly divisor.
        At an expiry requiring hourly elements, the permit pay also includes
        their hourly value multiplied by the divisor.
    """
    basis = basis_of(rules, terms)
    divisor = None if basis is None else basis.ferie_divisor
    if bucket.unit == "days":
        extra = terms.ferie_day_extra if bucket is LeaveBucket.FERIE else _ZERO
        return divisor, terms.monthly_pay + extra * (divisor or _ZERO)  # type: ignore[return-value]
    ratio = terms.part_time_ratio
    pay = terms.monthly_pay if ratio is None else terms.monthly_pay / ratio
    day = next((p.day_hours for p in rules.permits if p.bucket is bucket), None)
    if day is not None:
        return divisor * day, pay  # type: ignore[operator]
    if terms.deadline is not None and terms.deadline.hourly_elements:
        pay += (terms.hourly_pay_elements or _ZERO) * terms.hourly_divisor  # type: ignore[operator]
    return terms.hourly_divisor, pay  # type: ignore[return-value]


def excess_reason(
    basis: LeaveTermination,
    residuals: dict[LeaveBucket, Decimal],
    terms: SettlementTerms,
) -> str | None:
    """Return why leave taken beyond the accrual cannot be settled.

    Returns:
        ``leave_taken_beyond_accrual`` for a bucket other than the ferie, or
        for the ferie of a CCNL without a clause on the days in excess;
        :data:`EXCESS_NOT_STATED` when the employer's choice is not stated;
        ``None`` without an excess or with the choice.
    """
    overdrawn = {bucket for bucket, value in residuals.items() if value < _ZERO}
    if not overdrawn:
        return None
    if basis.excess_recovery is None or overdrawn != {LeaveBucket.FERIE}:
        return "leave_taken_beyond_accrual"
    return EXCESS_NOT_STATED if terms.recover_excess is None else None
