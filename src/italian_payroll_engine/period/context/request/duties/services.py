"""The hours of a month worked on the duties of a higher level."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.services import resolve_ccnl
from italian_payroll_engine.compensation.allowance.hourly.rules import (
    pay_hourly_allowances,
)
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.proration.duties.models import LevelPay
from italian_payroll_engine.compensation.proration.hourly.rules import hourly_ratio
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.context.request.chain.services import base_chain

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.hours.inputs import (
        ContributableHours,
        LevelHours,
    )
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.repository.ports import KnowledgeRepository

__all__ = ["pay_stated_hours", "with_level_hours"]

_FIELD = "PeriodFacts.ordinary_hours_worked.at_levels"


def _reject(reason: str) -> NoReturn:
    msg = f"{_FIELD}: {reason}"
    raise InvalidInputError(msg, field=_FIELD, feature="base_salary")


def with_level_hours(
    proration: RunProration,
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    repo: KnowledgeRepository,
) -> RunProration:
    """Return ``proration`` with the hours the request states at other levels.

    The hours counted from the calendar take the hourly pay the CCNL prints
    (:meth:`~italian_payroll_engine.compensation.proration.month.results.CountedHours.priced_on`).

    Returns:
        ``proration`` itself without such hours or when the run posts no
        monthly pay.  The hours are refused (``InvalidInputError``) for a
        worker the CCNL does not pay by the hour or sets no such clause for,
        beside ``contributable_hours`` and at a level whose hour pays no more
        than that of the employment.
    """
    other = request.contributable_hours
    if other is not None and other.at_levels:
        _reject("state them in ordinary_hours_worked, not in contributable_hours")
    stated = request.ordinary_hours_worked
    counted = proration.hourly
    if isinstance(counted, CountedHours):
        full, _ = base_chain(request, contract, worker_category, part_time=False)
        pay = contract.tctx.pay
        divisor = contract.ccnl.parameters.hourly_divisor.value_at(pay)
        hours = counted.priced_on(full.base, divisor)
        proration = replace(proration, hourly=hours)
    if stated is None or not stated.at_levels or not proration.posts_pay:
        return proration
    params = contract.ccnl.parameters
    spec, basis = params.hourly_pay, proration.hourly
    if basis is None and params.monthly_duty_hours is not None:
        return _monthly_hours(
            proration,
            request,
            contract,
            worker_category,
            stated,
            params.monthly_duty_hours,
        )
    if spec is None or basis is None or basis.rate is not None:
        _reject("the CCNL does not pay the worker by the hour of his level")
    if spec.higher_duties is None:
        _reject("the CCNL data hold no clause that pays hours at another level")
    if other is not None:
        _reject("contributable_hours cannot say at which level they were worked")
    ccnl = contract.ccnl
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    rule: Rule = (f"{name}:hourly_pay.higher_duties", spec.higher_duties)
    return replace(
        proration,
        hourly=_hourly_levels(basis, request, contract, worker_category, stated, repo),
        rules=(*proration.rules, rule),
    )


def _hourly_levels(
    basis: HourlyBasis,
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    stated: ContributableHours,
    repo: KnowledgeRepository,
) -> HourlyBasis:
    """Price hours that are paid instead of the hours at the own level.

    Returns:
        The hourly basis with a separate pay chain for each higher level.
    """
    own = base_chain(request, contract, worker_category)[0].base / basis.divisor
    levels: list[LevelPay] = []
    for item in stated.at_levels:
        level = _level(item, contract.ccnl)
        chain, _ = base_chain(
            replace(request, level_code=level.code),
            replace(contract, level=level),
            worker_category,
        )
        divisor = _divisor(level, request, contract, repo) or basis.divisor
        if chain.base / divisor <= own:
            _reject(f"level {level.code} pays no more than the level of the employment")
        levels.append(LevelPay(level.code, item.hours, chain, divisor, basis.in_cents))
    return replace(basis, levels=tuple(levels))


def _cash_pay(chain: MonthlyPayChain) -> Decimal:
    """Compare only cash pay between levels.

    Returns:
        Base pay, seniority and cash allowances.
    """
    return chain.base + chain.seniority + chain.allowances_total


def _monthly_hours(
    proration: RunProration,
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    stated: ContributableHours,
    provenance: RuleProvenance,
) -> RunProration:
    """Price exceptional, non-prevalent duties on top of a monthly wage.

    Returns:
        Proration with the separately payable premium and its rule source.
    """
    if stated.value - stated.own > stated.own:
        _reject("the hours at the higher levels must not predominate")
    if request.month_segments or request.higher_duties:
        _reject("exceptional higher hours require one employment level in the run")
    ccnl = contract.ccnl
    day = contract.tctx.pay
    own, _ = base_chain(request, contract, worker_category, part_time=False)
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    amount = Decimal(0)
    for item in stated.at_levels:
        level = _level(item, ccnl)
        higher, _ = base_chain(
            replace(request, level_code=level.code),
            replace(contract, level=level),
            worker_category,
            part_time=False,
        )
        if higher.base <= own.base:
            _reject(f"level {level.code} is not above the level of the employment")
        amount += (
            item.hours * max(Decimal(0), _cash_pay(higher) - _cash_pay(own)) / divisor
        )
    amount = money(amount)
    line = Allowance(
        code="HIGHER_DUTY_HOURS",
        description="difference for exceptional hours at higher levels",
        monthly=TimeSeries(
            periods=(ValidityPeriod(valid_from=day, valid_until=None, value=amount),)
        ),
        provenance=provenance,
    )
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    rule: Rule = (f"{name}:monthly_duty_hours", provenance)
    return replace(proration, duty_pay=(line, amount), rules=(*proration.rules, rule))


def _level(stated: LevelHours, ccnl: CCNL) -> Level:
    """Return the level the hours are stated at.

    Returns:
        The level.

    Raises:
        UnknownLevelError: When the CCNL has no such level.
    """
    found = next((x for x in ccnl.levels if x.code == stated.level_code), None)
    if found is None:
        raise UnknownLevelError(stated.level_code, ccnl.meta.ccnl_id)
    return found


def _divisor(
    level: Level,
    request: PeriodCalculationRequest,
    contract: RunContract,
    repo: KnowledgeRepository,
) -> Decimal | None:
    """Return the hours the monthly pay of ``level`` is of, when its own.

    The contract of the run holds the divisor of the worker's level: one that
    sets its own (Edilizia ANCE Art. 11, the discontinui: 208) takes the
    divisor of the CCNL on the hours of a level without one.

    Returns:
        The divisor times the part-time ratio; ``None`` when neither level sets
        one, and the divisor of the run holds.
    """
    series = level.hourly_divisor
    if series is None:
        if contract.level.hourly_divisor is None:
            return None
        series = resolve_ccnl(repo, request.ccnl_id).parameters.hourly_divisor
    return series.value_at(contract.tctx.competence) * hourly_ratio(
        request.weekly_hours, request.full_time_weekly_hours
    )


def pay_stated_hours(
    chain: MonthlyPayChain,
    request: PeriodCalculationRequest,
    proration: RunProration,
    day: date,
) -> MonthlyPayChain:
    """Return the pay of the run with what is owed on the hours it states.

    Args:
        chain: The pay of the run, the hours at another level left out.
        request: The period request.
        proration: The proration of the run.
        day: Competence day.

    Returns:
        ``chain`` with the elements quoted per hour on the hours at the level
        of the employment, and the hours at each higher level added.
    """
    paid = request.contributable_hours or request.ordinary_hours_worked
    chain = pay_hourly_allowances(chain, None if paid is None else paid.own, day)
    if proration.duty_pay is not None:
        chain = replace(chain, allowances=(*chain.allowances, proration.duty_pay))
    basis = proration.hourly
    if basis is not None:
        for level in basis.levels:
            chain = level.added_to(chain, day)
    return chain
