"""Compute the service and increment clocks used by regular pay."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.pension_fund.conversion.services import (
    kept_cycle_months,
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
    step_month,
)
from italian_payroll_engine.seniority.promotion.policies import (
    legacy_promotion_clocks,
    restart_passage,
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
    category: WorkerCategory | None,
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
        age_rule(rules.counted_from_age, category),
        fact.birth_date,
        hired,
        day,
        same_month=same_month,
    )
    freezes = freezes_of_hire(freezes_at(rules, level), raw, day, hired)
    if same_month:
        months = matured_without_freeze(months, freezes, fact, day, same_month=True)
    else:
        months = months_without_freeze(months, freezes, fact.as_of, day)
    return months_in_cohort(months, rules.hired_until, day, hired)


def same_month_clocks(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    category: WorkerCategory | None,
    pay: date,
    request: PeriodCalculationRequest | None = None,
) -> tuple[int, tuple[int, int] | None]:
    """Use one calendar-month clock for both pay and a stated award.

    Returns:
        Eligible months in pay and the award/run pair for a stated award.
        Pre-nomination apprenticeship does not accrue service since nomination.
    """
    period = getattr(request, "employment_period", None)
    hired = getattr(period, "started_on", None)
    ended = getattr(period, "ended_on", None)
    passage = restart_passage(rules, level, fact, hired, require_start=True)
    nomination = getattr(passage, "effective_on", pay)
    if nomination.replace(day=1) > pay.replace(day=1):
        passage = None
    anchor = fact if passage is None else replace(fact, months=0, as_of=nomination)
    monthly_fact = replace(anchor, as_of=anchor.as_of.replace(day=1))
    anniversary = anchor.as_of
    freezes = (
        ()
        if ended is None
        else freezes_of_hire(freezes_at(rules, level), 0, pay, hired)
    )
    for freeze in freezes:
        if freeze.valid_from <= anniversary < freeze.valid_until:
            anniversary = freeze.valid_until
    credit = request if passage is None else None

    def months_at(day: date, end: date | None = None) -> int:
        month = step_month(day, anniversary, end)
        raw = monthly_fact.service_months_on(month)
        if raw is None:
            return 0
        months = _clock_at(
            rules, monthly_fact, raw, category, month, level, hired, same_month=True
        )
        months = credited_increment_months(months, rules, credit) or 0
        months = max(0, months + (fact.step_months_adjustment or 0))
        return (
            next_january_months(monthly_fact, month, months)
            if rules.effective_from == "next_january"
            else months
        )

    now = months_at(pay, ended)
    return now, None if fact.earned is None else (months_at(fact.as_of), now)


def service_clocks(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    worker_category: WorkerCategory | None,
    pay: date,
    level_code: str,
) -> tuple[int | None, int | None, tuple[int, int] | None]:
    """Find the service recognised on the pay date.

    Returns:
        Ordinary service, increment service and the award/run pair, if stated.
    """
    fact, period = request.seniority, request.employment_period
    if fact is None:
        return None, None, None
    hired = None if period is None else period.started_on
    service_on = service_pay_date(pay, ccnl, period)
    rules = ccnl.parameters.seniority_increments
    timing = rules.step_start.for_category(worker_category)
    # The remaining-days clause uses its step cutoff for ordinary service too.
    ordinary = (
        seniority_months_at(
            fact,
            service_on,
            timing if isinstance(timing, int) else "next_month",
            ended_on=getattr(period, "ended_on", None),
        )
        or 0
    )
    converted = seniority_conversion(ccnl, request)
    months = (
        kept_seniority_months(request)
        if converted
        else _clock_at(
            rules, fact, ordinary, worker_category, service_on, level_code, hired
        )
    )
    if timing == "same_month" and not converted:
        clock, award = same_month_clocks(
            rules, level_code, fact, worker_category, service_on, request
        )
        return months, clock, award
    step_months: int | None = months
    if timing in {"half_month", "maturation_day"}:
        step_months = seniority_months_at(
            fact, service_on, timing, ended_on=getattr(period, "ended_on", None)
        )
    credited = credited_increment_months(step_months, rules, request) or 0
    clock = max(0, credited + (fact.step_months_adjustment or 0))
    clock = _january_clock(
        rules, fact, pay, clock, request, converted=converted is not None
    )
    reset, award = legacy_promotion_clocks(
        rules, level_code, fact, hired, pay, timing, months
    )
    clock = clock if reset is None else reset
    return months, clock, award if fact.earned is not None else None


def _january_clock(
    rules: SeniorityIncrements,
    fact: SeniorityFact,
    pay: date,
    clock: int,
    request: PeriodCalculationRequest,
    *,
    converted: bool,
) -> int:
    """Apply the January payday condition to the increment clock alone.

    Returns:
        Eligible service at the January boundary or at the fund election.
    """
    if rules.effective_from != "next_january":
        return clock
    if converted and rules.january_cycle is not None:
        return kept_cycle_months(request, rules)
    return next_january_months(
        fact, pay, clock, cycle=rules.january_cycle, cadence_months=rules.cadence_months
    )
