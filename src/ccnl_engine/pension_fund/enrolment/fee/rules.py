"""The fee a fund charges once when the worker joins it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.fund.models import EmployerFund
    from ccnl_engine.pension_fund.inputs import PensionFundEnrolment

__all__ = ["NO_FEE", "EnrolmentFeeDue", "enrolment_fee_due"]

_ZERO = Decimal(0)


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

    The fee falls in the month the worker joined the fund (Fon.Te.: "al
    momento dell'iscrizione [...] nella prima distinta di contribuzione
    utile"); a member who joined before the hiring, with an earlier
    employer, owes none.  Without the day of joining, the month of hiring,
    when a new hire may join, cannot tell.

    Args:
        fund: The fund of the enrolment.
        enrolment: The enrolment of the worker.
        hired: First day of the employment, ``None`` when not stated.
        competence: A day of the month of the run.

    Returns:
        The shares due, by the day of joining; nothing for a fund without
        a fee or before the fee applied.
    """
    fee = fund.enrolment_fee
    if fee is None:
        return EnrolmentFeeDue()
    joined = enrolment.enrolled_on
    if joined is None:
        return EnrolmentFeeDue(unknown=_same_month(hired, competence))
    if hired is not None and joined < hired:
        return EnrolmentFeeDue()
    if not _same_month(joined, competence) or fee.employer.period_at(joined) is None:
        return EnrolmentFeeDue()
    employee = (
        fee.employee.value_at(joined) if fee.employee.period_at(joined) else _ZERO
    )
    return EnrolmentFeeDue(employer=fee.employer.value_at(joined), employee=employee)


def _same_month(day: date | None, other: date) -> bool:
    return day is not None and (day.year, day.month) == (other.year, other.month)
