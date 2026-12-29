"""Name the hire date an allowance of the staff in service on a day needs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["cohort_allowance_issue"]


def cohort_allowance_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the issue of allowances left out for an unknown hire date.

    Returns:
        An incomplete issue naming the allowances of the level paid to the
        staff in service on a day (``Allowance.in_service_on``) and in force,
        when the employment period is not stated; else ``None``.  An allowance
        of a role is named by the roles.
    """
    if ctx.request.employment_period is not None:
        return None
    competence = ctx.contract.tctx.competence
    codes = sorted(
        a.code
        for a in ctx.contract.level.fixed_allowances
        if a.in_service_on is not None
        and a.role is None
        and a.monthly.applies_on(competence)
    )
    if not codes:
        return None
    return CalculationIssue(
        code="allowance_hire_date_unknown",
        capability="base_salary",
        message=(
            f"the CCNL pays {', '.join(codes)} to the workers in service on a day "
            "and the hire date is not stated: the amounts shown leave them out; "
            "state Employment.employment_period"
        ),
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.CONDITION,
    )
