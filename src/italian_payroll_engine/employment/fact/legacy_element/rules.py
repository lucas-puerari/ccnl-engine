"""The fact of a pay element kept for who was in service on a past day.

A limitation scoped by ``hired_by`` names an element the CCNL keeps for the workers
of that time and whose amount is not held (Chimica affini PMI art. 22, before 6
February 1987).  A worker hired by that day gets the limitation.  When only the
recognised seniority reaches back to it, the service may be of another employment:
the run asks for the fact.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["LEGACY_ELEMENT_FACT", "legacy_element_issue"]

LEGACY_ELEMENT_FACT = "legacy_pay_element"


def legacy_element_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing fact of a worker whose seniority alone reaches back.

    Returns:
        A missing-fact issue when the recognised seniority starts by the
        ``hired_by`` of a limitation of the level and the stated hire does not, or
        is not stated; else ``None``.
    """
    request = ctx.request
    service = request.seniority
    if service is None or request.legacy_pay_element is not None:
        return None
    period = request.employment_period
    hired_on = None if period is None else period.started_on
    level = ctx.contract.level.code
    for limitation in ctx.contract.ccnl.limitations:
        scope = limitation.applies_when
        day = scope.hired_by
        elsewhere = scope.levels is not None and level not in scope.levels
        if day is None or elsewhere:
            continue
        if service.service_months_on(day) is None or (
            hired_on is not None and hired_on <= day
        ):
            continue
        return CalculationIssue(
            code=f"{LEGACY_ELEMENT_FACT}_unknown",
            capability="base_salary",
            message=(
                f"the recognised seniority starts by {day} and the employment does "
                "not: whether the worker keeps a pay element of that time is not "
                f"known; state Employment.{LEGACY_ELEMENT_FACT}. {limitation.summary}"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=LEGACY_ELEMENT_FACT,
        )
    return None
