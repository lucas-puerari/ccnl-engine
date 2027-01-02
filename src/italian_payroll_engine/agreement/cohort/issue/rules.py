"""Name the fact a hire cohort needs and the run does not state."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.cohort.models import HireCohort

__all__ = ["leave_issue", "unplaced"]


def unplaced(cohort: HireCohort, hired_on: date | None) -> CalculationIssue:
    """Return the issue of a fact ``cohort`` needs and the run does not state.

    Returns:
        An incomplete issue on the hire date, else on the province of work.
    """
    what, fact, capability, field = (
        (
            "hire date",
            "seniority",
            _capability(cohort),
            "Employment.employment_period",
        )
        if hired_on is None
        else (
            "province of work",
            "work_province",
            "sickness",
            "PeriodFacts.work_province",
        )
    )
    return CalculationIssue(
        code="hire_cohort_unknown",
        capability=capability,
        message=(
            "the CCNL keeps its own rules for the workers hired by "
            f"{cohort.hired_until.isoformat()} and the {what} is not "
            f"stated: the run applies the rules of the CCNL; state {field}"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=fact,
    )


def _capability(cohort: HireCohort) -> str:
    """Return the capability the missing hire date of a cohort touches.

    Returns:
        ``tfr`` for the list of the TFR base, ``base_salary`` for apprenticeship
        tracks, ``seniority`` for the other rules.
    """
    if cohort.tfr_base is not None:
        return "tfr"
    return "base_salary" if cohort.apprenticeship else "seniority"


def leave_issue(cohort: HireCohort) -> CalculationIssue:
    """Return the issue of a cohort whose days of ferie need a role.

    Returns:
        An incomplete issue naming ``roles``.
    """
    return CalculationIssue(
        code="hire_cohort_leave_unknown",
        capability="leave",
        message=(
            f"the CCNL keeps {cohort.annual_leave_days} days of ferie for the "
            f"workers hired by {cohort.hired_until.isoformat()} who already had "
            "them, and the roles are not stated: the run credits the days of "
            f"the CCNL; state Employment.roles ({cohort.annual_leave_role} for "
            "a worker who had them, an empty set for none)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="roles",
    )
