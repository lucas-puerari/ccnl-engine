"""The regular pay chain of a run: the month's, and the one of its ratei."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.apprenticeship.dual.settlement import ratei_apprentice
from ccnl_engine.compensation.change.rules import (
    blended,
    blended_segments,
    segment_shares,
)
from ccnl_engine.compensation.element.services import _resolve_chain
from ccnl_engine.compensation.entry.step.rules import step_started_on
from ccnl_engine.compensation.seasonal.rules import with_seasonal_supplement
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.contract.types import Permanent
from ccnl_engine.employment.lodging.chain import with_lodging
from ccnl_engine.pay_item.services import _hours_value
from ccnl_engine.pension_fund.conversion.services import (
    kept_seniority_months,
    seniority_conversion,
)
from ccnl_engine.seniority.age.rules import months_from_age
from ccnl_engine.seniority.credit import credited_increment_months
from ccnl_engine.seniority.freeze.rules import (
    months_in_cohort,
    months_without_freeze,
)
from ccnl_engine.seniority.services import seniority_months_at
from ccnl_engine.working_time.flat_pay.rules import job_shared

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.change.rules import MonthChange, MonthSegment
    from ccnl_engine.compensation.element.types import (
        ApprenticeshipScaling,
        MonthlyPayChain,
    )
    from ccnl_engine.extra_month.models import ExtraMonthAccrual
    from ccnl_engine.period.context.agreement.services import RunContract
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["base_chain", "ratei_chain", "with_change"]


def base_chain(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    *,
    part_time: bool = True,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Return the pay chain of a regular month for the worker.

    A level can pay its seniority increments by category only (Servizi
    postali art. 35).  A worker of unknown category then has the increments
    that operai and impiegati share, none when they differ
    (``MonthlyPayChain.seniority_by_category``).  ``part_time`` false leaves
    the chain at full time whatever the weekly hours.

    Returns:
        The chain before any extra-month adjustment, and the apprenticeship
        scaling applied to it.
    """
    increments = contract.ccnl.parameters.seniority_increments
    if (
        worker_category is not None
        or request.seniority is None
        or not increments.requires_category(contract.level.code)
    ):
        return _category_chain(request, contract, worker_category, part_time=part_time)
    operaio, impiegato = (
        _category_chain(request, contract, category, part_time=part_time)
        for category in (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO)
    )
    if operaio == impiegato:
        return operaio
    chain, scaling = _category_chain(
        replace(request, seniority=None), contract, None, part_time=part_time
    )
    return replace(chain, seniority_by_category=True), scaling


def _category_chain(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    *,
    part_time: bool,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling | None]:
    """Return the pay chain of a regular month in one category.

    A worker who converted the seniority increments into fund
    contributions is paid only those matured by the request, frozen
    (:mod:`._seniority_conversion`).  ``part_time`` false leaves the chain
    at full time whatever the weekly hours.

    Returns:
        The chain before any extra-month adjustment, and the apprenticeship
        scaling applied to it.
    """
    months = seniority_months_at(
        request.seniority,
        contract.tctx.competence,
        contract.ccnl.parameters.seniority_increments.mid_month_days,
    )
    if months is not None and seniority_conversion(contract.ccnl, request):
        months = kept_seniority_months(request)
    elif months is not None and request.seniority is not None:
        period = request.employment_period
        increments = contract.ccnl.parameters.seniority_increments
        months = months_without_freeze(
            months_from_age(
                months,
                increments.counted_from_age,
                request.seniority.birth_date,
                None if period is None else period.started_on,
                contract.tctx.competence,
            ),
            increments.freezes,
            request.seniority.as_of,
            contract.tctx.competence,
        )
        months = months_in_cohort(
            months,
            increments.hired_until,
            contract.tctx.competence,
            None if period is None else period.started_on,
        )
    # An unknown apprenticeship duration counts the service alone (a lower
    # bound); other service-gated elements use the ordinary service months.
    increment_months = credited_increment_months(
        months, contract.ccnl.parameters.seniority_increments, request
    )
    chain, scaling = _resolve_chain(
        contract.ccnl,
        contract.level,
        request.contract_type,
        contract.tctx.competence,
        seniority_months=months,
        increment_months=increment_months,
        roles=request.roles or frozenset(),
        worker_category=worker_category,
        weekly_hours=_hours_value(request.weekly_hours) if part_time else None,
        full_time_weekly_hours=_hours_value(request.full_time_weekly_hours),
        hired_on=(
            None
            if request.employment_period is None
            else request.employment_period.started_on
        ),
        seniority=request.seniority,
        level_started_on=step_started_on(
            contract.ccnl,
            contract.ccnl.level_by_code(request.level_code),
            contract.level,
            request.level_started_on,
        ),
        career_months=(
            None
            if request.seniority is None
            else request.seniority.career_months_in_month(
                contract.tctx.competence.year, contract.tctx.competence.month
            )
        ),
    )
    chain = job_shared(chain, contract.ccnl, request.weekly_hours)
    chain = with_seasonal_supplement(chain, contract.ccnl, request)
    lodging = request.service_lodging
    return with_lodging(chain, lodging, contract.tctx.competence), scaling


def with_change(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    change: MonthChange,
    chains: tuple[MonthlyPayChain, MonthlyPayChain],
) -> tuple[MonthlyPayChain, MonthlyPayChain]:
    """Return the chain and the full-time chain of a month split by a promotion.

    The level before is priced with the seniority before the promotion.

    Returns:
        Each chain shared between the level before and the level of the run.
    """
    seniority = request.seniority
    before = replace(
        request,
        seniority=None if seniority is None else replace(seniority, promotion=None),
    )
    old = replace(contract, level=contract.ccnl.level_by_code(change.from_level))
    old_chain, _ = base_chain(before, old, worker_category)
    old_full, _ = base_chain(before, old, worker_category, part_time=False)
    chain, full_time = chains
    return (
        blended(old_chain, chain, change.share),
        blended(old_full, full_time, change.share),
    )


def with_segments(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    training_end: date | None = None,
) -> tuple[MonthlyPayChain, MonthlyPayChain]:
    """Return the chain and the full-time chain of a month paid by stretches.

    Each stretch of ``request.month_segments`` is priced at its level and
    weekly hours and weighs its share of the payable days of the month
    (:func:`~ccnl_engine.compensation.change.rules.segment_shares`).  An
    apprenticeship whose training ends on ``training_end`` adds a stretch
    from the next day, unless one starts on it, and every stretch from it
    is priced as an ordinary employment (D.Lgs. 81/2015 art. 42 c. 4).

    Returns:
        The chains of the month.
    """
    if training_end is not None:
        request = replace(
            request,
            month_segments=_with_stretch(
                request.month_segments, training_end + timedelta(days=1)
            ),
        )
    shares = segment_shares(request, contract.ccnl)
    parts, full = [], []
    for segment, share in zip(request.month_segments, shares, strict=True):
        qualified = training_end is not None and segment.starts_on > training_end
        terms = replace(
            request,
            level_code=segment.level_code,
            weekly_hours=segment.weekly_hours,
            contract_type=Permanent() if qualified else request.contract_type,
        )
        level = replace(contract, level=contract.ccnl.level_by_code(segment.level_code))
        parts.append((base_chain(terms, level, worker_category)[0], share))
        full.append((
            base_chain(terms, level, worker_category, part_time=False)[0],
            share,
        ))
    return blended_segments(tuple(parts)), blended_segments(tuple(full))


def _with_stretch(
    segments: tuple[MonthSegment, ...], day: date
) -> tuple[MonthSegment, ...]:
    """Return ``segments`` with one starting on ``day``, at the terms of that day.

    Returns:
        The segments in day order; unchanged when one already starts on
        ``day``.
    """
    if any(s.starts_on == day for s in segments):
        return segments
    current = segments[0]
    for segment in segments:
        if segment.starts_on <= day:
            current = segment
    added = replace(current, starts_on=day)
    return tuple(sorted((*segments, added), key=lambda s: s.starts_on))


def ratei_chain(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    change: MonthChange | None,
    chains: tuple[MonthlyPayChain, tuple[ExtraMonthAccrual, ...]],
) -> MonthlyPayChain:
    """Return the regular chain the ratei the run liquidates are paid at.

    The ratei are paid at the terms in force at the end of the month, the
    hours of each rateo weighed by their scale: a month paid by stretches
    pays them on the chain of its last terms, not on its mix of the
    stretches, which the scale already counts.  A first- or third-level
    apprentice's final settlement weighs them by the hours they accrued
    over, the promotion of the month included.

    Returns:
        The chain of ``chains``, of the month's last terms when it is paid
        by stretches, but for such a settlement.
    """
    chain, settlements = chains
    if settlements and request.month_segments:
        chain = base_chain(request, contract, worker_category)[0]
    ccnl_id = contract.ccnl.meta.ccnl_id
    apprentice = ratei_apprentice(request.contract_type, settlements, ccnl_id)
    if apprentice is None:
        return chain
    request = replace(request, contract_type=apprentice)
    ratei, _ = base_chain(request, contract, worker_category)
    if change is not None:
        pair = (ratei, ratei)
        ratei, _ = with_change(request, contract, worker_category, change, pair)
    return ratei
