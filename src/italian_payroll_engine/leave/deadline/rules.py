"""The regular run that pays the permits of a year left at their deadline."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.leave.deadline.models import PermitDeadline
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.run.types import PeriodId

__all__ = [
    "PERMIT_CARRYOVER_UNKNOWN",
    "carries_permits",
    "deadline_of",
    "lapsing_year",
]

_DECEMBER = 12

#: The employer's choice for the permits of a year left untaken is unknown.
PERMIT_CARRYOVER_UNKNOWN = CalculationIssue(
    code="permit_carryover_unknown",
    message=(
        "the CCNL pays the permits not taken within their year at its end or "
        "at the deadline of the next year, at the employer's choice: state "
        "EmployerProfile.permit_carryover; nothing is paid"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="permit_carryover",
    capability="leave",
)


def deadline_of(rules: LeaveRules | None, month: int) -> PermitDeadline | None:
    """Return the deadline of the permits a pay of ``month`` reads.

    Returns:
        That of the month, for a CCNL whose buckets lapse in two months;
        ``None`` without a deadline.
    """
    deadline = None if rules is None else rules.permit_deadline
    return None if deadline is None else deadline.of_month(month)


def carries_permits(deadline: PermitDeadline, employer: EmployerProfile) -> bool | None:
    """Return whether the permits of a year are carried to the deadline.

    Returns:
        ``True`` when the CCNL itself carries them, else the choice of the
        employer; not stated, ``False`` where the parties must agree on the
        carry and ``None`` elsewhere.
    """
    if deadline.carry_fixed:
        return True
    stated = employer.permit_carryover
    return False if stated is None and deadline.carry_by_agreement else stated


def lapsing_year(
    deadline: PermitDeadline, period: PeriodId, employer: EmployerProfile
) -> int | None:
    """Return the year whose permits lapse and are paid in ``period``.

    Returns:
        The year of ``period`` in December for an employer that pays at the
        end of the year, the year ``carry_years`` before in the month of the
        deadline for permits carried; ``None`` in any other month, or when
        the choice is not stated.
    """
    carry = carries_permits(deadline, employer)
    if carry is None:
        return None
    if period.month != (deadline.carry_until_month if carry else _DECEMBER):
        return None
    return period.year - deadline.carry_years if carry else period.year
