"""The regular pay chain of a run: the month's, and the one of its ratei."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.dual.settlement.rules import ratei_apprentice
from italian_payroll_engine.compensation.allowance.duration.rules import (
    increase_monthly_duty,
)
from italian_payroll_engine.compensation.change.rules import MonthSegment, blended
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.duties.rules import terms_day, with_duties
from italian_payroll_engine.compensation.element.models import (
    ChainSeniority,
    ChainWorker,
)
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.compensation.entry.step.rules import step_started_on
from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.compensation.seasonal.rules import with_seasonal_supplement
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.lodging.services import with_lodging
from italian_payroll_engine.pay_item.services import _hours_value
from italian_payroll_engine.pension_fund.conversion.services import (
    kept_seniority_months,
    seniority_conversion,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.seniority.age.rules import age_rule, months_from_age
from italian_payroll_engine.seniority.credit.rules import credited_increment_months
from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    months_in_cohort,
    months_without_freeze,
)
from italian_payroll_engine.seniority.maturation.rules import next_january_months
from italian_payroll_engine.seniority.promotion.rules import before_promotion
from italian_payroll_engine.seniority.services import seniority_months_at
from italian_payroll_engine.working_time.flat_pay.rules import job_shared

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.change.rules import MonthChange
    from italian_payroll_engine.compensation.element.types import (
        ApprenticeshipScaling,
        MonthlyPayChain,
    )
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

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
    hired_on = getattr(request.employment_period, "started_on", None)
    service_on = service_pay_date(
        contract.tctx.pay, contract.ccnl, request.employment_period
    )
    months = seniority_months_at(
        request.seniority,
        service_on,
        contract.ccnl.parameters.seniority_increments.mid_month_days,
    )
    if months is not None and seniority_conversion(contract.ccnl, request):
        months = kept_seniority_months(request)
    elif months is not None and request.seniority is not None:
        increments = contract.ccnl.parameters.seniority_increments
        months = months_without_freeze(
            months_from_age(
                months,
                age_rule(increments.counted_from_age, worker_category),
                request.seniority.birth_date,
                hired_on,
                service_on,
            ),
            freezes_of_hire(
                freezes_at(increments, request.level_code),
                months,
                service_on,
                hired_on,
            ),
            request.seniority.as_of,
            service_on,
        )
        months = months_in_cohort(
            months,
            increments.hired_until,
            service_on,
            hired_on,
        )
    # An unknown apprenticeship duration counts the service alone (a lower
    # bound); other service-gated elements use the ordinary service months.
    increment_months = credited_increment_months(
        months, contract.ccnl.parameters.seniority_increments, request
    )
    if increment_months is not None and request.seniority is not None:
        increment_months = max(
            0, increment_months + (request.seniority.step_months_adjustment or 0)
        )
        if (
            contract.ccnl.parameters.seniority_increments.effective_from
            == "next_january"
        ):
            increment_months = next_january_months(
                request.seniority, contract.tctx.pay, increment_months
            )
    chain, scaling = _resolve_chain(
        contract.ccnl,
        contract.level,
        request.contract_type,
        contract.tctx.pay,
        worker=ChainWorker(
            roles=request.held_roles,
            category=worker_category,
            weekly_hours=_hours_value(request.weekly_hours) if part_time else None,
            full_time_weekly_hours=_hours_value(request.full_time_weekly_hours),
            hired_on=hired_on,
        ),
        service=ChainSeniority(
            months=months,
            increment_months=increment_months,
            fact=request.seniority,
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
                    contract.tctx.pay.year, contract.tctx.pay.month
                )
            ),
        ),
    )
    chain = increase_monthly_duty(chain, request.cash_duty_days)
    chain = job_shared(chain, contract.ccnl, request.weekly_hours)
    chain = with_seasonal_supplement(chain, contract.ccnl, request)
    housed = with_lodging(
        chain, request.service_lodging, contract.tctx.pay, request.employment_period
    )
    return housed, scaling


def with_change(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    change: MonthChange,
    chains: tuple[MonthlyPayChain, MonthlyPayChain],
) -> MonthChains:
    """Return the chain and the full-time chain of a month split by a promotion.

    The level before is priced with the seniority before the promotion, the
    earlier one still in force.

    Returns:
        Each chain shared between the level before and the level of the run,
        with the chain of each level.
    """
    before = replace(request, seniority=before_promotion(request.seniority))
    old = replace(contract, level=contract.ccnl.level_by_code(change.from_level))
    old_chain, _ = base_chain(before, old, worker_category)
    old_full, _ = base_chain(before, old, worker_category, part_time=False)
    chain, full_time = chains
    return MonthChains(
        blended(old_chain, chain, change.share),
        blended(old_full, full_time, change.share),
        ((contract.tctx.competence, old_chain), (change.starts_on, chain)),
        (old_full, full_time),
        tuple(
            MonthSegment(starts_on, level_code, request.weekly_hours)
            for starts_on, level_code in (
                (contract.tctx.competence, change.from_level),
                (change.starts_on, request.level_code),
            )
        ),
    )


def ratei_chain(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    change: MonthChange | None,
    chains: tuple[MonthlyPayChain, tuple[ExtraMonthAccrual, ...]],
) -> MonthlyPayChain:
    """Return the regular chain the ratei the run liquidates are paid at.

    The ratei are paid at the terms in force at the end of the month, the
    hours of each rateo weighed by their scale: a month paid by stretches,
    or split by a promotion, pays them on the chain of its last terms, not
    on its mix of the stretches, which the scale already counts.  A
    first- or third-level apprentice's final settlement weighs them by the
    hours they accrued over, the promotion of the month included.

    Returns:
        The chain of ``chains``, of the month's last terms when they change
        in the month, but for such a settlement.
    """
    chain, settlements = chains
    if settlements and (request.month_segments or change is not None):
        chain = base_chain(request, contract, worker_category)[0]
        closing = terms_day(request, RunKind.REGULAR)
        chain = with_duties(chain, request, contract.ccnl, closing)
    ccnl_id = contract.ccnl.meta.ccnl_id
    apprentice = ratei_apprentice(request.contract_type, settlements, ccnl_id)
    if apprentice is None:
        return chain
    request = replace(request, contract_type=apprentice)
    ratei, _ = base_chain(request, contract, worker_category)
    if change is not None:
        pair = (ratei, ratei)
        ratei = with_change(request, contract, worker_category, change, pair).month
    return ratei
