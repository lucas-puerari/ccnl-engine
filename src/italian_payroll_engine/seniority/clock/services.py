"""Compute the service and increment clocks used by regular pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.pension_fund.conversion.services import (
    kept_seniority_months,
    seniority_conversion,
)
from italian_payroll_engine.seniority.age.rules import age_rule, months_from_age
from italian_payroll_engine.seniority.credit.rules import credited_increment_months
from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    matured_without_freeze,
    months_in_cohort,
    months_without_freeze,
)
from italian_payroll_engine.seniority.maturation.rules import (
    next_january_months,
    seniority_months_at,
    step_service_date,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.seniority.models import SeniorityIncrements


def _clock_at(
    rules: SeniorityIncrements,
    fact: SeniorityFact,
    raw: int,
    worker_category: WorkerCategory | None,
    day: date,
    level: str,
    hired: date | None,
    *,
    same_month: bool = False,
) -> int:
    """Apply the cohort, age and freeze rules to one cutoff.

    Returns:
        The eligible months, before adjustment or apprenticeship credit.
    """
    months = months_from_age(
        raw,
        age_rule(rules.counted_from_age, worker_category),
        fact.birth_date,
        hired,
        day,
    )
    freezes = freezes_of_hire(freezes_at(rules, level), raw, day, hired)
    if same_month:
        months = matured_without_freeze(months, freezes, fact, day)
    else:
        months = months_without_freeze(months, freezes, fact.as_of, day)
    return months_in_cohort(months, rules.hired_until, day, hired)


def service_clocks(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    worker_category: WorkerCategory | None,
    pay: date,
    level_code: str,
) -> tuple[int | None, int | None]:
    """Find the service recognised on the pay date.

    Returns:
        Ordinary service and service for increments, before a nomination reset.
    """
    fact, period = request.seniority, request.employment_period
    if fact is None:
        return None, None
    hired = None if period is None else period.started_on
    service_on = service_pay_date(pay, ccnl, period)
    rules = ccnl.parameters.seniority_increments
    timing = rules.step_start.for_category(worker_category)
    # The legacy remaining-days clause keeps its existing service reference.
    ordinary = (
        seniority_months_at(
            fact, service_on, timing if isinstance(timing, int) else "next_month"
        )
        or 0
    )
    if seniority_conversion(ccnl, request):
        months = step_months = kept_seniority_months(request)
    else:
        months = _clock_at(
            rules, fact, ordinary, worker_category, service_on, level_code, hired
        )
        step_months = months
        if timing == "same_month":
            end = None if period is None else period.ended_on
            cutoff = step_service_date(service_on, timing, end)
            step_months = _clock_at(
                rules,
                fact,
                fact.service_months_on(cutoff) or 0,
                worker_category,
                cutoff,
                level_code,
                hired,
                same_month=True,
            )
    credited = credited_increment_months(step_months, rules, request) or 0
    increment_months = max(0, credited + (fact.step_months_adjustment or 0))
    if rules.effective_from == "next_january":
        increment_months = next_january_months(fact, pay, increment_months)
    return months, increment_months
