"""Take the rules of the hire cohort of the worker of the run."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.cohort.rules import hire_date, with_hire_cohort
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.leave.models import LeaveEntitlementTier

if TYPE_CHECKING:
    from ccnl_engine.agreement.cohort.models import HireCohort
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.run.types import PeriodId

__all__ = ["cohort_issue", "cohort_of", "with_cohorts"]


def cohort_of(ccnl: CCNL, request: PeriodCalculationRequest) -> HireCohort | None:
    """Return the first cohort of ``ccnl`` the worker of ``request`` is in.

    Returns:
        The cohort, ``None`` when the worker is in none or a fact the first
        possible one needs is not stated.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    hired_on = hire_date(request.employment_period, request.seniority)
    for cohort in work.hire_cohorts:
        held = cohort.holds(hired_on, request.employer.subsector, request.work_province)
        if held is not False:
            return cohort if held else None
    return None


def with_cohorts(
    ccnl: CCNL, request: PeriodCalculationRequest, period_id: PeriodId
) -> CCNL:
    """Return ``ccnl`` with the rules of the worker's hire cohort.

    The sickness rules and days of ferie of the cohort
    (:class:`~ccnl_engine.agreement.cohort.models.HireCohort`) replace the
    CCNL's, and its increments for a level they price (a level the cohort
    has no amount for keeps the CCNL's); then the base salaries of the hire cohort
    (:func:`~ccnl_engine.compensation.cohort.rules.with_hire_cohort`).

    Returns:
        ``ccnl`` with the rules of the cohort, or unchanged.
    """
    cohort = cohort_of(ccnl, request)
    work = ccnl.work_rules
    if cohort is not None and work is not None:
        update: dict[str, object] = {}
        if cohort.sickness_rules is not None:
            update["sickness_rules"] = cohort.sickness_rules
        days = cohort.annual_leave_days
        if days is not None and work.leave_rules is not None:
            tier = LeaveEntitlementTier(service_months_min=0, annual_days=days)
            update["leave_rules"] = work.leave_rules.model_copy(
                update={"default_annual_days": days, "entitlement_tiers": (tier,)}
            )
        changed: dict[str, object] = {"work_rules": work.model_copy(update=update)}
        own = cohort.seniority_increments
        if own is not None and request.level_code in own.amount_by_level:
            changed["parameters"] = ccnl.parameters.model_copy(
                update={"seniority_increments": own}
            )
        ccnl = ccnl.model_copy(update=changed)
    return with_hire_cohort(
        ccnl, request.employment_period, request.seniority, period_id
    )


def cohort_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the issue of a hire cohort the run cannot place the worker in.

    Returns:
        An incomplete issue when the first cohort of the CCNL no stated fact
        rules the worker out misses the hire date (``seniority``) or the
        province of work (``work_province``): the run applies the rules of
        the CCNL; else ``None``.
    """
    request = ctx.request
    work = ctx.contract.ccnl.work_rules
    hired_on = hire_date(request.employment_period, request.seniority)
    for cohort in () if work is None else work.hire_cohorts:
        held = cohort.holds(hired_on, request.employer.subsector, request.work_province)
        if held is None:
            what, fact = (
                ("hire date", "seniority")
                if hired_on is None
                else ("province of work", "work_province")
            )
            return CalculationIssue(
                code="hire_cohort_unknown",
                capability="seniority" if hired_on is None else "sickness",
                message=(
                    "the CCNL keeps its own rules for the workers hired by "
                    f"{cohort.hired_until.isoformat()} and the {what} is not "
                    "stated: the run applies the rules of the CCNL; state "
                    + (
                        "Employment.employment_period"
                        if hired_on is None
                        else "PeriodFacts.work_province"
                    )
                ),
                status=CalculationStatus.INCOMPLETE,
                fact=fact,
            )
        if held:
            return None
    return None
