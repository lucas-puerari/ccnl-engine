"""Prorate an increment first payable in the second fortnight."""

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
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


def fortnight_discount(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    clock: int,
    pay: date,
    rate: Decimal,
) -> Decimal:
    """Compare the eligible steps with those already due before this month.

    Returns:
        The unpaid half of the new flat step, or zero at the cap or when
        no new step matured in the first fortnight.
    """
    previous = fact.service_months_on(pay.replace(day=1) - timedelta(days=1)) or 0
    previous = min(clock, max(0, previous + (fact.step_months_adjustment or 0)))
    matured = _resolve_seniority_count(rules, level, None, clock)
    held = _resolve_seniority_count(rules, level, None, previous)
    advance = (matured - held) * rate
    return advance - money(advance / 2)


def half_month_seniority(
    rules: SeniorityIncrements,
    level: str,
    service: ChainSeniority,
    worker: ChainWorker,
    pay: date,
    full: Decimal,
) -> Decimal:
    """Keep old awards whole while a new flat increment starts on the 16th.

    Returns:
        Amount due for this month before part-time scaling.
    """
    fact, clock = service.fact, service.increment_months
    if rules.step_start.for_category(worker.category) != "half_month" or not full:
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
    return full - fortnight_discount(rules, level, fact, clock, pay, rate)
