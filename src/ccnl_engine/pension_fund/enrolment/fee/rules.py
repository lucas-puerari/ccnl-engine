"""The fee a fund charges once when the worker joins it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.fund.models import EnrolmentFeeTiming

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.fund.models import EmployerFund
    from ccnl_engine.pension_fund.inputs import PensionFundEnrolment

__all__ = ["NO_FEE", "EnrolmentFeeDue", "enrolment_fee_due"]

_ZERO = Decimal(0)
_MONTHS = 12
_QUARTER = 3

#: Months between the joining of a worker in service and the window, at least.
_NOTICE_MONTHS = 2


@dataclass(frozen=True, slots=True)
class EnrolmentFeeDue:
    """The fee of the enrolment a run charges.

    Attributes:
        employer: Employer share, zero when the run charges none.
        employee: Worker share, zero when the run charges none.
        unknown: Whether the fee may fall in the run and the enrolment does
            not state the day the worker joined.
    """

    employer: Decimal = _ZERO
    employee: Decimal = _ZERO
    unknown: bool = False


#: A run that charges no fee and need not.
NO_FEE = EnrolmentFeeDue()


def enrolment_fee_due(
    fund: EmployerFund,
    enrolment: PensionFundEnrolment,
    hired: date | None,
    competence: date,
) -> EnrolmentFeeDue:
    """Return the fee of the enrolment the run of ``competence`` charges.

    The fee falls in the month the fund sets from the day of joining
    (:class:`~ccnl_engine.fund.models.EnrolmentFeeTiming`); a member who
    joined before the hiring, with an earlier employer, owes none.  Without
    the day of joining, the run that would carry the fee of a worker who
    joined at the hiring cannot tell.

    Args:
        fund: The fund of the enrolment.
        enrolment: The enrolment of the worker.
        hired: First day of the employment, ``None`` when not stated.
        competence: A day of the month of the run.

    Returns:
        The shares due, at the amounts of the month of the run; nothing for
        a fund without a fee or before the fee applied.
    """
    fee = fund.enrolment_fee
    if fee is None or (fee.contributors_only and enrolment.tfr_only):
        return EnrolmentFeeDue()
    joined = enrolment.enrolled_on
    run = _month(competence)
    if joined is None:
        at_hiring = hired is not None and _charged_in(fee.timing, hired, hired) == run
        return EnrolmentFeeDue(unknown=at_hiring)
    if hired is not None and joined < hired:
        return EnrolmentFeeDue()
    charged = _charged_in(fee.timing, joined, hired)
    if charged != run or fee.employer.period_at(competence) is None:
        return EnrolmentFeeDue()
    employee = (
        fee.employee.value_at(competence)
        if fee.employee.period_at(competence)
        else _ZERO
    )
    return EnrolmentFeeDue(
        employer=fee.employer.value_at(competence), employee=employee
    )


def _month(day: date) -> int:
    """Return the number of the month of ``day``.

    Returns:
        The months since year zero: January of every year is a multiple of 12.
    """
    return day.year * _MONTHS + day.month - 1


def _charged_in(timing: EnrolmentFeeTiming, joined: date, hired: date | None) -> int:
    """Return the month whose pay carries the fee of a worker who joined.

    Returns:
        The month, numbered by :func:`_month`.
    """
    month = _month(joined)
    if timing is EnrolmentFeeTiming.JOINING_MONTH:
        return month
    in_service = hired is None or _month(hired) != month
    if timing is EnrolmentFeeTiming.QUARTERLY_WINDOW and in_service:
        earliest = month + _NOTICE_MONTHS
        return earliest + -earliest % _QUARTER
    return month + 1
