"""Prorate a new step whose payment starts within the competence month."""

from __future__ import annotations

from calendar import monthrange
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.seniority.maturation.rules import seniority_months_at
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.models import (
        ChainSeniority,
        ChainWorker,
    )
    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.seniority.models import SeniorityIncrements


def new_step_discount(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    clock: int,
    pay: date,
    rate: Decimal,
    *,
    paid_fraction: Decimal,
) -> Decimal:
    """Compare the eligible steps with those already due before this month.

    Returns:
        The unpaid fraction of a new flat step, zero if no new step matured.
    """
    prior = pay.replace(day=1) - timedelta(days=1)
    previous = seniority_months_at(fact, prior, "same_month") or 0
    previous = min(clock, max(0, previous + (fact.step_months_adjustment or 0)))
    matured = _resolve_seniority_count(rules, level, None, clock)
    held = _resolve_seniority_count(rules, level, None, previous)
    advance = (matured - held) * rate
    return advance - money(advance * paid_fraction)


def prorated_seniority(
    rules: SeniorityIncrements,
    level: str,
    service: ChainSeniority,
    worker: ChainWorker,
    pay: date,
    full: Decimal,
) -> Decimal:
    """Keep old awards whole while a new flat increment starts within the month.

    Returns:
        Amount due for this month before part-time scaling.
    """
    fact, clock = service.fact, service.increment_months
    timing = rules.step_start.for_category(worker.category)
    if timing not in {"half_month", "maturation_day"} or not full:
        return full
    if fact is None or clock is None:
        return full
    rate = _seniority_amount(
        rules,
        level,
        1,
        pay,
        worker_category=worker.category,
        is_apprentice=False,
        seniority_months=None,
        roles=worker.roles,
    )
    fraction = (
        Decimal("0.5")
        if timing == "half_month"
        else anniversary_fraction(pay, fact.as_of.day, service.ended_on)
    )
    return full - new_step_discount(
        rules, level, fact, clock, pay, rate, paid_fraction=fraction
    )


def anniversary_fraction(
    pay: date, anniversary_day: int, ended_on: date | None
) -> Decimal:
    """Count the anniversary itself among the paid calendar days.

    Returns:
        The share of the paid month from maturation, including the last day
        of employment. A missing anniversary falls on the month's last day.
    """
    last = monthrange(pay.year, pay.month)[1]
    paid_days = last
    if ended_on is not None and ended_on.replace(day=1) == pay.replace(day=1):
        paid_days = ended_on.day
    first_due = min(anniversary_day, last)
    return Decimal(max(0, paid_days - first_due + 1)) / paid_days
