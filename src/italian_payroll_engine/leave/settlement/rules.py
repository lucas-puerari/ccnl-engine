"""What a residual of leave is valued at, and which buckets cannot be settled."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.settlement.models import SettlementTerms

__all__ = [
    "EXCESS_NOT_STATED",
    "TAKEN_BEYOND_ACCRUAL",
    "basis_of",
    "faults_of",
    "quota_of",
    "reduction_cashout_due",
]

_ZERO = Decimal(0)
#: Reason of ferie taken in excess whose recovery the employer did not state.
EXCESS_NOT_STATED = "excess_recovery_not_stated"
#: Reason of a bucket taken beyond its accrual that no clause lets withhold.
TAKEN_BEYOND_ACCRUAL = "leave_taken_beyond_accrual"


def basis_of(rules: LeaveRules, terms: SettlementTerms) -> LeaveTermination | None:
    """Return the basis the residual is valued at.

    Returns:
        The termination basis, or hourly permits only at an hourly deadline.
    """
    deadline = terms.deadline
    if deadline is not None and deadline.permits_hourly:
        return LeaveTermination(permits_hourly=True)
    return rules.termination


def reduction_cashout_due(terms: SettlementTerms) -> bool:
    """Check the clause for the separate working-time reduction bank.

    Returns:
        True on exit when the agreement provides this cashout.
    """
    rules = terms.leave.rules
    basis = None if rules is None else rules.termination
    return (
        terms.deadline is None
        and basis is not None
        and basis.reduction_cashout is not None
    )


def _bucket_basis(
    bucket: LeaveBucket, rules: LeaveRules, terms: SettlementTerms
) -> LeaveTermination | None:
    """Return the basis of ``bucket``: hourly for a bank that prices its hours.

    A clause that pays the unspent hours of the bank with the premium of
    their kind values them by the hour (ASSIV art. 82); a bank without one
    keeps the termination basis (Sanità: no clause values the hour).

    Returns:
        The basis with hourly permits for a bank with ``kind_premiums``, and
        for one with its own hour even without a termination basis, with its
        own divisor for a permit in days; the original basis for ferie, the
        other permits and the other banks.
    """
    if bucket in terms.hour_bases:
        return LeaveTermination(permits_hourly=True)
    basis = basis_of(rules, terms)
    if (
        basis is not None
        and basis.permit_day_divisor is not None
        and bucket.unit == "days"
        and bucket is not LeaveBucket.FERIE
    ):
        return basis.model_copy(update={"ferie_divisor": basis.permit_day_divisor})
    if basis is not None and bucket is LeaveBucket.WORKING_TIME_REDUCTION:
        return basis.model_copy(update={"permits_hourly": True})
    bank = rules.banked_overtime
    if (
        basis is not None
        and bank is not None
        and (bank.kind_premiums or bank.cashout_overtime)
        and bank.bucket is bucket
    ):
        return basis.model_copy(update={"permits_hourly": True})
    return basis


def faults_of(
    rules: LeaveRules, residuals: dict[LeaveBucket, Decimal], terms: SettlementTerms
) -> dict[LeaveBucket, str]:
    """Return the buckets that cannot be settled, each with its reason.

    Returns:
        The reason code of each faulty bucket; empty when all can be settled.
    """
    found = {b: _fault(b, value, rules, terms) for b, value in residuals.items()}
    return {bucket: reason for bucket, reason in found.items() if reason is not None}


def _fault(
    bucket: LeaveBucket, twelfths: Decimal, rules: LeaveRules, terms: SettlementTerms
) -> str | None:
    """Return why the residual of ``bucket`` cannot be paid or withheld.

    Returns:
        :data:`TAKEN_BEYOND_ACCRUAL` for an excess no clause lets the employer
        withhold, :data:`EXCESS_NOT_STATED` when its choice is not stated, the
        code of the missing basis of a residual; ``None`` without a fault.
    """
    if twelfths == _ZERO:
        return None
    basis = _bucket_basis(bucket, rules, terms)
    if basis is None:
        return "termination_basis_not_sourced"
    if twelfths < _ZERO:
        if basis.excess_recovery is None or bucket is not LeaveBucket.FERIE:
            return TAKEN_BEYOND_ACCRUAL
        return EXCESS_NOT_STATED if terms.recover_excess is None else None
    daily = {p.bucket for p in rules.permits if p.day_hours is not None}
    if bucket.unit == "days" or bucket in daily:
        missing = basis.ferie_divisor is None
        return "termination_basis_not_sourced" if missing else None
    hourly = basis.permits_hourly and terms.hourly_divisor is not None
    return None if hourly else "permit_basis_not_sourced"


def quota_of(
    bucket: LeaveBucket,
    rules: LeaveRules,
    terms: SettlementTerms,
    *,
    residual: bool = True,
) -> tuple[Decimal, Decimal]:
    """Return the divisor of one day or hour of ``bucket``, and the pay divided.

    Returns:
        ``(divisor, pay)``: the ferie divisor of the monthly pay, the ferie
        daily extra added, for the buckets in days; for a permit counted
        in hours, of the full-time monthly pay, the ferie divisor times the
        hours of a day of a bucket paid by the day, else the hourly divisor.
        At an expiry requiring hourly elements, the permit pay also includes
        their hourly value multiplied by the divisor.  A bucket with an hour of
        its own (``hour_bases``) has the divisor and the pay of that hour.
    """
    if (own := terms.hour_bases.get(bucket)) is not None:
        return own.divisor, own.monthly
    basis = _bucket_basis(bucket, rules, terms)
    divisor = None if basis is None else basis.ferie_divisor
    if bucket.unit == "days":
        extra = terms.ferie_day_extra if bucket is LeaveBucket.FERIE else _ZERO
        pay = terms.monthly_pay
        if (
            residual
            and bucket is LeaveBucket.FERIE
            and terms.vertical_ferie_pay is not None
        ):
            pay = terms.vertical_ferie_pay
        return divisor, pay + extra * (divisor or _ZERO)  # type: ignore[return-value]
    ratio = terms.part_time_ratio
    pay = terms.monthly_pay if ratio is None else terms.monthly_pay / ratio
    day = next((p.day_hours for p in rules.permits if p.bucket is bucket), None)
    if day is not None:
        return divisor * day, pay  # type: ignore[operator]
    if terms.deadline is not None and terms.deadline.hourly_elements:
        pay += (terms.hourly_pay_elements or _ZERO) * terms.hourly_divisor  # type: ignore[operator]
    return terms.hourly_divisor, pay  # type: ignore[return-value]
