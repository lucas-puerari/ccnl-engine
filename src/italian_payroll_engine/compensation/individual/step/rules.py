"""Step increases that absorb a protected individual salary element."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.maturation.rules import next_january_months
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )
    from italian_payroll_engine.seniority.inputs import SeniorityFact


def step_increase(
    ccnl: CCNL, level_code: str, fact: SeniorityFact | None, granted: date, day: date
) -> Decimal:
    """Value at ``day`` of steps newly payable since ``granted``.

    Returns:
        The increase in the tiered monthly step pay, or zero when the
        agreement does not opt in or the caller has stated no service fact.
    """
    rules = ccnl.parameters.seniority_increments
    if not ccnl.parameters.absorb_seniority_steps or fact is None or day <= granted:
        return Decimal(0)

    def payable_count(at: date) -> int:
        months = max(
            0,
            fact.months_in_month(at.year, at.month)
            + (fact.step_months_adjustment or 0),
        )
        if rules.effective_from == "next_january":
            months = next_january_months(fact, at, months)
        return _resolve_seniority_count(rules, level_code, None, months)

    before, after = payable_count(granted), payable_count(day)
    if after <= before:
        return Decimal(0)
    return _seniority_amount(
        rules,
        level_code,
        after,
        day,
        worker_category=None,
        is_apprentice=False,
        seniority_months=None,
    ) - _seniority_amount(
        rules,
        level_code,
        before,
        day,
        worker_category=None,
        is_apprentice=False,
        seniority_months=None,
    )


def relative_reduction(
    ccnl: CCNL,
    rule: RelativeAbsorption,
    fact: SeniorityFact | None,
    granted: date,
    day: date,
) -> Decimal:
    """Find the amount absorbed by increases beyond the comparator grade.

    Returns:
        The positive change of the difference in minima, plus the bare step
        differential for each newly earned step (not restructuring pay).
    """
    if day <= granted:
        return Decimal(0)
    levels = {level.code: level.base_salary for level in ccnl.levels}
    target, comparison = levels[rule.level], levels[rule.comparison_level]
    differential = target.value_at(day) - comparison.value_at(day)
    previous = target.value_at(granted) - comparison.value_at(granted)
    return max(Decimal(0), differential - previous) + _relative_steps(
        ccnl, rule, fact, granted, day
    )


def _relative_steps(
    ccnl: CCNL,
    rule: RelativeAbsorption,
    fact: SeniorityFact | None,
    granted: date,
    day: date,
) -> Decimal:
    """Return the comparative value of newly earned bare steps.

    Returns:
        Zero without a service fact, or the bare differential times new steps.
    """
    if fact is None:
        return Decimal(0)
    rules = ccnl.parameters.seniority_increments
    adjustment = fact.step_months_adjustment or 0
    before, after = (
        _resolve_seniority_count(
            rules,
            rule.level,
            None,
            max(0, (fact.service_months_on(at.replace(day=1)) or 0) + adjustment),
        )
        for at in (granted, day)
    )
    return max(0, after - before) * rule.bare_step_difference
