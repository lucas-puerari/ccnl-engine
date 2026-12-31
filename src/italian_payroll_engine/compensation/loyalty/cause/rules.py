"""Whether the cause of the end of an employment pays the loyalty twelfths."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.loyalty.rules import LoyaltySettlement
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import TerminationCause

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod


def _missing(fact: str) -> LoyaltySettlement:
    """Flag a missing closing-run fact without guessing an award.

    Returns:
        An incomplete settlement naming the missing fact.
    """
    return LoyaltySettlement(
        issues=(
            CalculationIssue(
                code=f"loyalty_{fact}_unknown",
                message=(
                    "the loyalty award at the end of the employment needs "
                    f"EmploymentPeriod.{fact}, which is not stated"
                ),
                capability="base_salary",
                status=CalculationStatus.INCOMPLETE,
                fact=fact,
                cause=IssueCause.FACT,
            ),
        )
    )


def _cause_settlement(period: EmploymentPeriod) -> LoyaltySettlement | None:
    """Return the settlement the end's cause decides, ``None`` when it pays.

    A non-disciplinary dismissal pays, and so does a resignation in the
    protected period of a parent: "le indennità previste [...] per il caso
    di licenziamento" (D.Lgs. 151/2001 art. 55 c. 1).

    Returns:
        ``None`` when the twelfths are due; else nothing or a missing fact.
    """
    if period.ended_by is None:
        return _missing("ended_by")
    if period.ended_by is TerminationCause.RESIGNATION:
        protected = period.naspi_case is NaspiCase.PROTECTED_MATERNITY
        return None if protected else LoyaltySettlement()
    if period.ended_by is not TerminationCause.DISMISSAL:
        return LoyaltySettlement()
    if period.disciplinary_dismissal is None:
        return _missing("disciplinary_dismissal")
    return LoyaltySettlement() if period.disciplinary_dismissal else None
