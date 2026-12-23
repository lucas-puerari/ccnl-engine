"""The missing fact of the pay elements that depend on the employer's section."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.cohort.rules import in_service_on
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["section_element_issue"]

_FACT = "legacy_section_applicable"


def section_element_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name the unstated section when the run pays an element by section.

    Returns:
        An incomplete issue naming the elements paid at the amount of the
        section in force; ``None`` when the employer states its section or
        no element of the worker depends on it.
    """
    if ctx.request.employer.legacy_section_applicable is not None:
        return None
    elements = [a.code for a, _ in ctx.chain.allowances if a.legacy_section is False]
    cohort = ctx.contract.ccnl.parameters.seniority_increments.in_service_cohort
    if (
        cohort is not None
        and cohort.legacy_section is False
        and ctx.chain.seniority
        and in_service_on(ctx.request.employment_period, cohort.in_service_on)
    ):
        elements.append("the maximum of the seniority increments")
    if not elements:
        return None
    return CalculationIssue(
        code="missing_fact",
        capability="base_salary",
        message=(
            f"the CCNL sets {', '.join(elements)} by the section of the "
            f"employer (EmployerProfile.{_FACT}), which is not stated: the run "
            "pays the section in force, not the legacy one"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=_FACT,
        cause=IssueCause.FACT,
    )
