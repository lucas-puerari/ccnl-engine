"""Step increases that absorb a protected individual salary element."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.seniority.cadence.rules import months_before_change
from italian_payroll_engine.seniority.clock.services import service_clocks
from italian_payroll_engine.seniority.maturation.rules import next_january_months
from italian_payroll_engine.seniority.promotion.policies import (
    award_months,
    promotion_months,
)
from italian_payroll_engine.seniority.repricing.rules import earned_increment_span
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
    term_excluded,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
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
    *,
    request: PeriodCalculationRequest | None = None,
    category: WorkerCategory | None = None,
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
        ccnl, rule, fact, granted, day, request=request, category=category
    )


def _relative_steps(
    ccnl: CCNL,
    rule: RelativeAbsorption,
    fact: SeniorityFact | None,
    granted: date,
    day: date,
    *,
    request: PeriodCalculationRequest | None = None,
    category: WorkerCategory | None = None,
) -> Decimal:
    """Return the comparative value of newly earned bare steps.

    Returns:
        Zero without a service fact, or the bare differential times new steps.
    """
    if fact is None:
        return Decimal(0)
    before, after = (
        _payable_span(ccnl, rule.level, fact, at, request, category)[1]
        for at in (granted, day)
    )
    return max(0, after - before) * rule.bare_step_difference


def _payable_span(
    ccnl: CCNL,
    level: str,
    fact: SeniorityFact,
    at: date,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> tuple[int, int]:
    """Read the same clocks, restart and stated award as the pay chain.

    Returns:
        The starting schedule slot and the payable steps on that schedule;
        a fixed earned award is not itself a new step.
    """
    rules = ccnl.parameters.seniority_increments
    if request is None:
        service = fact.service_months_on(at.replace(day=1)) or 0
        standalone = max(0, service + (fact.step_months_adjustment or 0))
        if fact.earned is None:
            return 0, _resolve_seniority_count(
                rules, level, None, standalone, worker_category=category
            )
        return earned_increment_span(
            rules, level, fact.earned, fact.months, service, worker_category=category
        )
    if isinstance(request.contract_type, Apprentice) or term_excluded(
        rules, request.contract_type
    ):
        return 0, 0
    if at < fact.as_of and fact.service_months_on(at) is None:
        return 0, 0
    months, adjusted = service_clocks(ccnl, request, category, at, level)
    at_change = months_before_change(rules.cadence_change, fact)
    hired = getattr(request.employment_period, "started_on", None)
    reset = promotion_months(rules, level, fact, hired, at)
    if fact.earned is not None and months is not None:
        then, now = award_months(rules, level, fact, hired, months, reset)
        return earned_increment_span(
            rules,
            level,
            fact.earned,
            then,
            now,
            worker_category=category,
            months_at_change=at_change,
        )
    clock = reset if reset is not None else adjusted if adjusted is not None else months
    return 0, _resolve_seniority_count(
        rules, level, None, clock, worker_category=category, months_at_change=at_change
    )


def shared_step_absorption(
    ccnl: CCNL,
    level: str,
    elements: tuple[IndividualElement, ...],
    day: date,
    seniority: SeniorityFact | None,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> dict[str, Decimal]:
    """Allocate each step once when a relative guarantee and personal pay coexist.

    Returns:
        The step absorption per participating element. Personal amounts use
        the step first, then the guarantee takes up to the bare differential
        from what is left. Without both types, the ordinary rules apply.
    """
    relative = ccnl.parameters.relative_individual_absorption
    if relative is None or level != relative.level:
        return {}
    claims = _step_claims(elements, relative)
    if not claims:
        return {}
    absorbed = dict.fromkeys(claims, Decimal(0))
    first = min(start for start, _, _ in claims.values())
    for paid_on, amount in paid_steps(
        ccnl, level, seniority, first, day, request=request, category=category
    ):
        available = amount
        for code, (start, monthly, limit) in claims.items():
            # This monthly relative clause pays a step from the first of its month.
            if paid_on.replace(day=1) <= start:
                continue
            take = min(available, limit, monthly - absorbed[code])
            absorbed[code] += take
            available -= take
    return absorbed


def _step_claims(
    elements: tuple[IndividualElement, ...], relative: RelativeAbsorption
) -> dict[str, tuple[date, Decimal, Decimal]]:
    """Gather the dated balances that share steps with the guarantee.

    Returns:
        Grant date, balance and per-step cap by element code, in priority
        order; empty when there is no pair to coordinate.
    """
    personal: dict[str, tuple[date, Decimal, Decimal]] = {}
    guarantee = None
    for element in elements:
        if (start := element.as_of) is None:
            continue
        if element.steps_only:
            personal[element.code] = (start, element.monthly, element.monthly)
        elif element.code == relative.code and element.absorbable:
            guarantee = (start, element.monthly, relative.bare_step_difference)
    if not personal or guarantee is None:
        return {}
    return {**personal, relative.code: guarantee}


def paid_step_increase(
    ccnl: CCNL,
    level: str,
    fact: SeniorityFact | None,
    granted: date,
    day: date,
    *,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> Decimal:
    """Value newly paid steps without absorbing any change in the table.

    Returns:
        The full amounts of the new steps when first paid, or zero when none
        are paid. A later change of their rate does not revalue absorption.
    """
    return sum(
        (
            amount
            for _, amount in paid_steps(
                ccnl, level, fact, granted, day, request=request, category=category
            )
        ),
        Decimal(0),
    )


def paid_steps(
    ccnl: CCNL,
    level: str,
    fact: SeniorityFact | None,
    granted: date,
    day: date,
    *,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> Iterator[tuple[date, Decimal]]:
    """Walk the newly payable schedule slots.

    Yields:
        The first pay date and value of each newly payable step.
    """
    if fact is None or day <= granted:
        return
    _, held = _payable_span(ccnl, level, fact, granted, request, category)
    _, latest = _payable_span(ccnl, level, fact, day, request, category)

    def value(count: int, paid_on: date) -> Decimal:
        """Price the schedule through this slot.

        Returns:
            The combined step amount at the given date.
        """
        return _seniority_amount(
            ccnl.parameters.seniority_increments,
            level,
            count,
            paid_on,
            worker_category=category,
            is_apprentice=False,
            seniority_months=None,
        )

    dates = _pay_dates(granted, day)
    while held < latest:
        # The last date is the run itself, at which payable equals latest.
        paid_on = next(dates)
        start, payable = _payable_span(ccnl, level, fact, paid_on, request, category)
        for slot in range(start + held + 1, start + payable + 1):
            yield paid_on, value(slot, paid_on) - value(slot - 1, paid_on)
        held = max(held, payable)


def _pay_dates(granted: date, day: date) -> Iterator[date]:
    """Walk the monthly step pay dates after the date of the stated balance.

    Yields:
        The first day of each intervening month, then the pay date of the run.
    """
    first = granted.replace(day=1)
    last = day.replace(day=1)
    while first < last:
        first = (first + timedelta(days=32)).replace(day=1)
        if first < last:
            yield first
    yield day
