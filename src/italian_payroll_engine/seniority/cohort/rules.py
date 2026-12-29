"""The staff of an old renewal whose increments keep a frozen amount."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.cohort.rules import in_service_on
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = ["FROZEN_INCREMENTS_UNKNOWN", "frozen_increments_issue", "frozen_unstated"]

#: Issue of increments whose frozen amount the worker does not state.
FROZEN_INCREMENTS_UNKNOWN = "frozen_increments_unknown"


def frozen_unstated(
    increments: SeniorityIncrements,
    request: PeriodCalculationRequest,
    category: WorkerCategory | None,
) -> bool:
    """Return whether the worker keeps increments the run does not know.

    Returns:
        ``True`` for a worker in service on the day of the frozen cohort, of
        one of its categories or of an unknown one, whose
        ``SeniorityFact.earned`` is not stated.  Without a seniority the issue
        is that of the increments to count, unless the CCNL has none left.
    """
    cohort, fact = increments.frozen_cohort, request.seniority
    return (
        cohort is not None
        and (category is None or category in cohort.categories)
        and in_service_on(request.employment_period, cohort.in_service_on)
        and (not increments.maximum_count if fact is None else fact.earned is None)
    )


def frozen_increments_issue(
    capability: str, source: SourceLocation | None, category: WorkerCategory | None
) -> CalculationIssue:
    """Return the issue that asks for the increments the worker keeps.

    Returns:
        One incomplete issue; it names the category too when unknown.
    """
    known = "" if category is not None else ", and the category (Employment.category)"
    return CalculationIssue(
        code=FROZEN_INCREMENTS_UNKNOWN,
        capability=capability,
        message=(
            "the worker was in service when the CCNL froze the increments "
            "already matured, which that staff keeps apart from what the later "
            "staff has: the amount shown is the one of the later staff; state the "
            "increments and their amount as the payslip prints them "
            f"(SeniorityFact.earned){known}"
        ),
        status=CalculationStatus.INCOMPLETE,
        source=source,
        fact="earned",
    )
