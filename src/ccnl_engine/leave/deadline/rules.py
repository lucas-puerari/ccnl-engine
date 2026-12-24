"""The regular run that pays the permits of a year left at their deadline."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.employer.inputs import EmployerProfile
    from ccnl_engine.leave.deadline.models import PermitDeadline
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.run.types import PeriodId

__all__ = ["carries_permits", "deadline_of", "lapsing_year"]

_DECEMBER = 12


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
        employer, ``None`` when not stated.
    """
    return True if deadline.carry_fixed else employer.permit_carryover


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
