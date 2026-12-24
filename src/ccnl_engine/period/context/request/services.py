"""Resolution of the context of one run from its request.

The loads and resolutions run in a fixed order, so that when several inputs
are invalid the same error is raised first on every call.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.absence.named.rules import with_named_leaves
from ccnl_engine.absence.named.validators import within_their_clause
from ccnl_engine.apprenticeship.completion import contribution_contract, training_end
from ccnl_engine.apprenticeship.net_cap.rules import capped_on_contributions
from ccnl_engine.compensation.allowance.hourly import pay_hourly_allowances
from ccnl_engine.compensation.change.rules import month_change
from ccnl_engine.compensation.equalisation.rules import equalisation_outcome
from ccnl_engine.compensation.hourly.services import upcoming_percentages
from ccnl_engine.compensation.presence.rules import add_daily_presence
from ccnl_engine.compensation.proration.services import run_proration
from ccnl_engine.compensation.una_tantum.rules import una_tantum_events
from ccnl_engine.contribution.rate.rules import resolve_rates
from ccnl_engine.employment.category.rules import resolve_worker_category
from ccnl_engine.employment.contract.types import Permanent
from ccnl_engine.employment.full_time.rules import with_contract_full_time
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.employment.lodging.rules import lodging_fringe
from ccnl_engine.extra_month.liquidation.services import run_settlements
from ccnl_engine.extra_month.monthly.services import paid_days
from ccnl_engine.extra_month.offset.services import offset_fourteenth
from ccnl_engine.extra_month.qualification.services import month_accrual_rule
from ccnl_engine.extra_month.services import run_accrual, run_fraction
from ccnl_engine.leave.inputs import ferie_days_taken
from ccnl_engine.pay_item.facade import CompetencePeriod
from ccnl_engine.pay_item.policies import PolicyContext
from ccnl_engine.pay_item.services import _apply_extra_month_policy
from ccnl_engine.period.context.agreement.category.services import with_premiums
from ccnl_engine.period.context.agreement.services import load_contract
from ccnl_engine.period.context.outcome.services import with_outcomes
from ccnl_engine.period.context.request.chain import (
    base_chain,
    ratei_chain,
)
from ccnl_engine.period.context.request.month.services import month_chains
from ccnl_engine.period.context.services import RunContext
from ccnl_engine.period.payslip.services import resolve_payment
from ccnl_engine.variable_pay.reflection.services import absence_pay, run_month_pay
from ccnl_engine.variable_pay.travel.agreed.services import month_pay
from ccnl_engine.withholding.plan.services import (
    resolve_withholding_schedule,
    upcoming_recurring_gross,
)

if TYPE_CHECKING:
    from ccnl_engine.compensation.element.types import (
        ApprenticeshipScaling,
        MonthlyPayChain,
    )
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.pay_item.policies import PolicyResolver
    from ccnl_engine.period.context.agreement.services import RunContract
    from ccnl_engine.period.ports import KnowledgeRepository
    from ccnl_engine.period.requests import PeriodCalculationRequest
    from ccnl_engine.run.models import RunKind

__all__ = ["build_context"]


def _completed_request(
    request: PeriodCalculationRequest, contract: RunContract
) -> tuple[PeriodCalculationRequest, Apprentice | None]:
    """Convert completed training to qualified employment for all run stages.

    Returns:
        The effective request and the original apprentice, if converted.
    """
    apprentice = request.contract_type
    if not isinstance(apprentice, Apprentice):
        return request, None
    hired_on = (
        request.employment_period.started_on if request.employment_period else None
    )
    end = training_end(contract.ccnl, contract.level, apprentice, hired_on)
    if end is not None and contract.tctx.competence > end:
        return replace(request, contract_type=Permanent()), apprentice
    return request, None


def _remember_completion(ctx: RunContext, completed: Apprentice | None) -> RunContext:
    """Keep the original contract for the decision and the contributions.

    The apprentice rates continue for twelve months after the training
    (:func:`~ccnl_engine.apprenticeship.completion.contribution_contract`).

    Returns:
        The context with the original apprentice when training has ended.
    """
    if completed is None:
        return ctx
    request = ctx.request
    hired_on = (
        request.employment_period.started_on if request.employment_period else None
    )
    end = training_end(ctx.contract.ccnl, ctx.contract.level, completed, hired_on)
    benefit = contribution_contract(completed, end, ctx.contract.tctx.competence)
    return replace(ctx, completed_apprentice=completed, contribution_apprentice=benefit)


def _with_equalisation(
    request: PeriodCalculationRequest, contract: RunContract, kind: RunKind
) -> tuple[PeriodCalculationRequest, RunContract]:
    """Add the elemento perequativo the run pays to its events.

    Returns:
        The request with the bonus of the element, and the contract naming
        the element left out when the employer does not state whether it
        has second-level bargaining. Multiple omitted elements are named.
    """
    outcome = equalisation_outcome(request, contract.ccnl, kind)
    if outcome.events:
        request = replace(request, events=(*request.events, *outcome.events))
    unknown_codes = outcome.unknown_codes or (
        (outcome.unknown,) if outcome.unknown is not None else ()
    )
    if unknown_codes:
        unknown = (*contract.premium_unknown, *unknown_codes)
        contract = replace(contract, premium_unknown=unknown)
    return request, contract


def build_context(
    request: PeriodCalculationRequest,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
) -> RunContext:
    """Normalise ``request`` into the context of its run.

    Returns:
        The run context.
    """
    contract = with_premiums(load_contract(request, repo), request, repo)
    worker_category = resolve_worker_category(
        contract.ccnl, contract.level, request.category
    )
    request = replace(
        with_contract_full_time(request, contract),
        events=within_their_clause(
            with_named_leaves(request.events, contract.ccnl),
            contract.ccnl,
            worker_category,
        ),
    )
    competence, fiscal_year = contract.tctx.competence, contract.tctx.fiscal_year
    request, completed = _completed_request(request, contract)
    chain, apprenticeship = base_chain(request, contract, worker_category)
    if apprenticeship is not None and contract.ccnl.parameters.apprentice_net_cap:
        chain, apprenticeship = _net_capped(
            request, contract, worker_category, chain, apprenticeship
        )
    full_time, _ = base_chain(request, contract, worker_category, part_time=False)
    settlements = run_settlements(request, contract.ccnl)
    payment = resolve_payment(request)
    kind = payment.run_id.kind
    change = month_change(request, contract.ccnl, kind)
    month = month_chains(
        request, contract, worker_category, (change, kind), (chain, full_time)
    )
    chain, full_time = month.month, month.full_time
    ratei = month_pay(
        ratei_chain(request, contract, worker_category, change, (chain, settlements)),
        contract.ccnl,
        request,
    )
    una_tantum, _ = una_tantum_events(request, contract.ccnl, payment.run_id.kind)
    if una_tantum:
        request = replace(request, events=(*request.events, *una_tantum))
    request, contract = _with_equalisation(request, contract, payment.run_id.kind)
    request = lodging_fringe(request, chain, payment.run_id.kind)
    schedule = resolve_withholding_schedule(request, payment, contract.ccnl, competence)
    opening = request.opening_state
    withholding = schedule.position(payment, opening.cash.paid_runs)
    upcoming_gross = upcoming_recurring_gross(
        chain,
        withholding.upcoming,
        request.employment_period,
        month_accrual_rule(contract.ccnl, worker_category),
        request.work_pattern,
        contract.ccnl.parameters.fourteenth_prior_extra_offset,
        request.prior_extra_month_amount,
        paid_days(request),
    )
    accrual = run_accrual(request, contract.ccnl, competence)
    regular_chain = chain
    proration = run_proration(request, contract.ccnl, kind, worker_category)
    if proration.hourly is not None:
        upcoming_gross += upcoming_percentages(
            contract.ccnl,
            chain,
            competence,
            withholding.upcoming,
            request.contract_type,
            request.roles,
        )
    chain = proration.apply(
        _apply_extra_month_policy(
            run_month_pay(chain, contract.ccnl, request, kind),
            kind,
            run_fraction(accrual),
        )
    )
    if payment.run_id.kind in {"regular", "termination"} and proration.posts_pay:
        paid = request.contributable_hours or request.ordinary_hours_worked
        hours = None if paid is None else paid.value
        chain = pay_hourly_allowances(chain, hours, competence)
    if payment.run_id.kind == "fourteenth":
        chain = offset_fourteenth(
            chain,
            contract.ccnl.parameters.fourteenth_prior_extra_offset,
            request.employment_period,
            request.prior_extra_month_amount,
            run_fraction(accrual),
        )
    if payment.run_id.kind == "regular":
        chain = add_daily_presence(
            absence_pay(chain, contract.ccnl, request, competence),
            contract.ccnl.parameters.daily_presence_allowances,
            competence,
            request.held_roles,
            request.presence_days,
            request.site_presence_days,
            ferie_days_taken(request.events),
            tabellare=full_time.base,
            week_days=request.full_time_week_days,
        )
    return with_outcomes(
        _remember_completion(
            RunContext(
                request=request,
                repo=repo,
                resolver=resolver,
                contract=contract,
                withholding_schedule=schedule,
                withholding=withholding,
                worker_category=worker_category,
                chain=chain,
                apprenticeship=apprenticeship,
                payment=payment,
                upcoming_gross=upcoming_gross,
                accrual=accrual,
                var_pay_rules=repo.load_variable_pay_rules(fiscal_year),
                policy_context=PolicyContext(
                    year=fiscal_year,
                    as_of=competence,
                    ccnl_id=contract.ccnl.meta.ccnl_id,
                    sector=contract.ccnl.meta.tax_sector,
                    gross_ytd=opening.cash.earnings.gross,
                ),
                cp=CompetencePeriod(
                    year=request.period_id.year, month=request.period_id.month
                ),
                regular_chain=regular_chain,
                ratei_chain=ratei,
                proration=proration,
                settlements=settlements,
                full_time_chain=full_time,
                month_chains=month,
            ),
            completed,
        )
    )


def _net_capped(
    request: PeriodCalculationRequest,
    contract: RunContract,
    worker_category: WorkerCategory | None,
    chain: MonthlyPayChain,
    scaling: ApprenticeshipScaling,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling]:
    """Cap the apprentice's pay at the qualified worker's net on contributions.

    Returns:
        The chain and scaling of :func:`capped_on_contributions`, against the
        chain of a permanent worker of the same level.
    """
    rules = contract.year_rules
    qualified, _ = base_chain(
        replace(request, contract_type=Permanent()), contract, worker_category
    )
    apprentice = resolve_rates(rules, request.contract_type, worker_category)
    ordinary = resolve_rates(rules, Permanent(), worker_category)
    return capped_on_contributions(
        chain,
        scaling,
        qualified,
        apprentice.employee_rate,
        ordinary.employee_rate,
    )
