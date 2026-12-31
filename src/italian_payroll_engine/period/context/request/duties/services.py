"""The hours of a month worked on the duties of a higher level."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.catalog.services import resolve_ccnl
from italian_payroll_engine.compensation.allowance.hourly.rules import (
    pay_hourly_allowances,
)
from italian_payroll_engine.compensation.proration.duties.models import LevelPay
from italian_payroll_engine.compensation.proration.hourly.rules import hourly_ratio
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.period.context.request.chain.services import base_chain

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.hours.inputs import LevelHours
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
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
    spec, basis = contract.ccnl.parameters.hourly_pay, proration.hourly
    if spec is None or basis is None or basis.rate is not None:
        _reject("the CCNL does not pay the worker by the hour of his level")
    if spec.higher_duties is None:
        _reject("the CCNL data hold no clause that pays hours at another level")
    if other is not None:
        _reject("contributable_hours cannot say at which level they were worked")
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
    ccnl = contract.ccnl
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    rule: Rule = (f"{name}:hourly_pay.higher_duties", spec.higher_duties)
    return replace(
        proration,
        hourly=replace(basis, levels=tuple(levels)),
        rules=(*proration.rules, rule),
    )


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
    basis = proration.hourly
    if basis is not None:
        for level in basis.levels:
            chain = level.added_to(chain, day)
    return chain
