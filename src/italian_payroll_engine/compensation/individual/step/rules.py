"""Step increases that absorb a protected individual salary element."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.cadence.rules import months_before_change
from italian_payroll_engine.seniority.clock.services import service_clocks
from italian_payroll_engine.seniority.maturation.rules import (
    next_january_months,
    step_service_date,
)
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
        service = (
            fact.service_months_on(
                step_service_date(at, rules.step_start.for_category(category))
            )
            or 0
        )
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
    reset = promotion_months(
        rules,
        level,
        fact,
        hired,
        at,
        category=category,
        ended_on=getattr(request.employment_period, "ended_on", None),
    )
    stated_clock = (
        months if rules.step_start.for_category(category) != "same_month" else adjusted
    )
    if fact.earned is not None and stated_clock is not None:
        then, now = award_months(
            rules, level, fact, hired, stated_clock, reset, category=category
        )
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


@dataclass(frozen=True, slots=True)
class _Claim:
    element: IndividualElement
    start: date
    guarantee: bool


@dataclass(frozen=True, slots=True)
class _Rise:
    day: date
    amount: Decimal
    guarantee_limit: Decimal
    step: bool = False


def shared_absorption(
    ccnl: CCNL,
    level: str,
    elements: tuple[IndividualElement, ...],
    day: date,
    seniority: SeniorityFact | None,
    request: PeriodCalculationRequest | None,
    category: WorkerCategory | None,
) -> dict[str, Decimal]:
    """Allocate each ABI pay rise once across personal pay and the guarantee.

    Returns:
        The total reduction of every participating balance, including zero
        when nothing has been absorbed, in priority order.
    """
    relative = ccnl.parameters.relative_individual_absorption
    if relative is None:
        return {}
    claims = _claims(ccnl, level, elements, relative)
    if not claims:
        return {}
    first = min(c.start for c in claims)
    step_claims = [c.start for c in claims if c.element.steps_only or c.guarantee]
    rises = list(_table_rises(ccnl, level, relative, first, day))
    if step_claims:
        rises.extend(
            _Rise(
                paid_on.replace(day=1), amount, relative.bare_step_difference, step=True
            )
            for paid_on, amount in paid_steps(
                ccnl,
                level,
                seniority,
                min(step_claims),
                day,
                request=request,
                category=category,
            )
        )
    absorbed = dict.fromkeys((c.element.code for c in claims), Decimal(0))
    for rise in sorted(rises, key=lambda r: r.day):
        _allocate_rise(
            rise, claims, absorbed, ccnl.parameters.minimum_not_absorbed_from
        )
    return absorbed


def _claims(
    ccnl: CCNL,
    level: str,
    elements: tuple[IndividualElement, ...],
    relative: RelativeAbsorption,
) -> list[_Claim]:
    """Collect dated absorbable balances, personal amounts first.

    Returns:
        Eligible balances in the order they shall absorb each rise.

    Raises:
        InvalidInputError: An ordinary absorbable balance needs a wage table
            in force on its statement date.
    """
    personal: list[_Claim] = []
    guarantee: list[_Claim] = []
    minima = ccnl.level_by_code(level).base_salary
    for element in elements:
        start = element.as_of
        if start is None or not (element.steps_only or element.absorbable):
            continue
        is_guarantee = not element.steps_only and (level, element.code) == (
            relative.level,
            relative.code,
        )
        if not (element.steps_only or is_guarantee):
            base = minima.period_at(start)
            if base is None or base.value is None:
                msg = (
                    f"IndividualElement {element.code!r} is stated on {start}, "
                    f"a day the level {level} has no minimo to absorb from"
                )
                raise InvalidInputError(
                    msg, field="IndividualElement.as_of", feature="base_salary"
                )
        (guarantee if is_guarantee else personal).append(
            _Claim(element, start, is_guarantee)
        )
    return personal + guarantee


def _table_rises(
    ccnl: CCNL, level: str, relative: RelativeAbsorption, first: date, day: date
) -> Iterator[_Rise]:
    """Walk increases of the minimum after the first balance was stated.

    Yields:
        Each rise, with its differential cap for the promotion guarantee.
    """
    target = ccnl.level_by_code(level).base_salary
    comparison = ccnl.level_by_code(relative.comparison_level).base_salary
    for previous, period in pairwise(target.periods):
        at = period.valid_from
        if not first < at <= day or previous.value is None or period.value is None:
            continue
        amount = period.value - previous.value
        if amount > 0:
            limit = Decimal(0)
            if level == relative.level:
                comparator_rise = comparison.value_at(at) - comparison.value_at(
                    at - timedelta(days=1)
                )
                limit = max(Decimal(0), amount - comparator_rise)
            yield _Rise(at, amount, limit)


def _allocate_rise(
    rise: _Rise,
    claims: list[_Claim],
    absorbed: dict[str, Decimal],
    protected_from: date | None,
) -> None:
    """Spend the rise once, up to each still-eligible balance."""
    left = rise.amount
    for claim in claims:
        element = claim.element
        if rise.day <= claim.start or (
            not claim.guarantee and rise.step != element.steps_only
        ):
            continue
        if (
            not (claim.guarantee or rise.step)
            and protected_from is not None
            and rise.day >= protected_from
        ):
            continue
        cap = rise.guarantee_limit if claim.guarantee else left
        take = min(left, cap, element.monthly - absorbed[element.code])
        absorbed[element.code] += take
        left -= take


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
