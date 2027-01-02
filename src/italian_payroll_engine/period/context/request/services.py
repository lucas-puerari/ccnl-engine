"""Resolution of the context of one run from its request.

Loads run in a fixed order for deterministic input errors.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.named.rules import with_named_leaves
from italian_payroll_engine.absence.named.validators import within_their_clause
from italian_payroll_engine.apprenticeship.completion.rules import (
    contribution_contract,
    training_end,
)
from italian_payroll_engine.calendar.services import advance_schedules
from italian_payroll_engine.catalog.services import resolve_ccnl
from italian_payroll_engine.compensation.duties.rules import split_month
from italian_payroll_engine.compensation.entry.profile.rules import with_entry_profile
from italian_payroll_engine.compensation.entry.term.rules import on_term_level
from italian_payroll_engine.compensation.equalisation.rules import equalisation_outcome
from italian_payroll_engine.compensation.hourly.services import upcoming_percentages
from italian_payroll_engine.compensation.presence.part_time.rules import presence_shares
from italian_payroll_engine.compensation.presence.rules import (
    add_daily_presence,
    rates_of,
)
from italian_payroll_engine.compensation.proration.services import run_proration
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.employment.category.rules import resolve_worker_category
from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.employment.full_time.rules import with_contract_full_time
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.lodging.rules import lodging_fringe
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.extra_month.monthly.services import paid_days
from italian_payroll_engine.extra_month.offset.services import offset_fourteenth
from italian_payroll_engine.extra_month.qualification.services import month_accrual_rule
from italian_payroll_engine.extra_month.services import run_accrual, run_fraction
from italian_payroll_engine.leave.inputs import ferie_days_taken
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.services import _apply_extra_month_policy
from italian_payroll_engine.period.context.agreement.category.services import (
    with_premiums,
)
from italian_payroll_engine.period.context.agreement.services import load_contract
from italian_payroll_engine.period.context.outcome.services import with_outcomes
from italian_payroll_engine.period.context.request.absence.services import (
    with_employed_absences,
)
from italian_payroll_engine.period.context.request.chain.services import (
    base_chain,
    ratei_chain,
)
from italian_payroll_engine.period.context.request.duties.services import (
    pay_stated_hours,
    with_level_hours,
)
from italian_payroll_engine.period.context.request.material.services import (
    with_level_material,
)
from italian_payroll_engine.period.context.request.month.services import month_chains
from italian_payroll_engine.period.context.request.net_cap.services import net_capped
from italian_payroll_engine.period.context.request.qualified.services import (
    qualified_chain,
)
from italian_payroll_engine.period.context.request.week.services import (
    with_default_week,
)
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.payslip.services import resolve_payment
from italian_payroll_engine.seniority.freeze.rules import frozen_training
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay
from italian_payroll_engine.severance.public.regime.rules import with_public_regime
from italian_payroll_engine.variable_pay.reflection.services import (
    absence_pay,
    run_month_pay,
)
from italian_payroll_engine.variable_pay.travel.agreed.services import month_pay
from italian_payroll_engine.withholding.plan.services import (
    resolve_withholding_schedule,
    upcoming_recurring_gross,
    worked_slots,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.models import RunKind

__all__ = ["build_context"]


def _completed_request(
    request: PeriodCalculationRequest, contract: RunContract
) -> tuple[PeriodCalculationRequest, RunContract, Apprentice | None]:
    """Convert completed training to qualified employment.

    Returns:
        The effective request, the contract whose increments leave out the
        training the CCNL does not count, and the original apprentice, if
        converted.
    """
    apprentice = request.contract_type
    if not isinstance(apprentice, Apprentice):
        return request, contract, None
    hired_on = (
        request.employment_period.started_on if request.employment_period else None
    )
    end = training_end(
        contract.ccnl, contract.level, apprentice, hired_on, contract.tctx.competence
    )
    contract = _with_training_frozen(contract, hired_on, end)
    if end is not None and contract.tctx.competence > end:
        return replace(request, contract_type=Permanent()), contract, apprentice
    return request, contract, None


def _with_training_frozen(
    contract: RunContract, hired_on: date | None, end: date | None
) -> RunContract:
    """Freeze training months outside increment accrual.

    Returns:
        ``contract`` with the rules of :func:`frozen_training`, or itself.
    """
    parameters = contract.ccnl.parameters
    rules = frozen_training(parameters.seniority_increments, hired_on, end)
    if rules is parameters.seniority_increments:
        return contract
    parameters = parameters.model_copy(update={"seniority_increments": rules})
    ccnl = contract.ccnl.model_copy(update={"parameters": parameters})
    return replace(contract, ccnl=ccnl)


def _remember_completion(ctx: RunContext, completed: Apprentice | None) -> RunContext:
    """Keep apprentice decisions and twelve months of post-training rates.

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


def _with_absences(
    request: PeriodCalculationRequest,
    contract: RunContract,
    category: WorkerCategory | None,
) -> PeriodCalculationRequest:
    """Normalize the worker's schedule and absences before pricing them.

    Returns:
        The request with the contractual week and the eligible absences.
    """
    request = with_employed_absences(
        with_contract_full_time(request, contract), contract.ccnl
    )
    return replace(
        request,
        events=within_their_clause(
            with_named_leaves(request.events, contract.ccnl, request.level_code),
            contract.ccnl,
            category,
            request.held_roles,
        ),
    )


def build_context(
    request: PeriodCalculationRequest,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
) -> RunContext:
    """Normalise ``request`` into the context of its run.

    Returns:
        The run context.
    """
    return with_outcomes(build_pay_context(request, repo, resolver))


def build_pay_context(
    request: PeriodCalculationRequest,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
) -> RunContext:
    """Prepare monthly pay without assessing the downstream run outcomes.

    Returns:
        The pay context used by the regular run and counterfactual wage quotes.
    """
    ccnl = resolve_ccnl(repo, request.ccnl_id)
    request = on_term_level(with_entry_profile(request, ccnl), ccnl)
    request, defaulted_subsector = with_level_material(request, repo)
    request, defaulted_week = with_default_week(request, ccnl)
    contract = with_premiums(load_contract(request, repo), request, repo)
    request, public_regime_notice = with_public_regime(request, contract.ccnl.meta)
    worker_category = resolve_worker_category(
        contract.ccnl, contract.level, request.category
    )
    request = _with_absences(request, contract, worker_category)
    competence, fiscal_year = contract.tctx.competence, contract.tctx.fiscal_year
    request, contract, completed = _completed_request(request, contract)
    chain, apprenticeship = net_capped(
        request,
        contract,
        worker_category,
        completed,
        base_chain(request, contract, worker_category),
    )
    full_time, _ = base_chain(request, contract, worker_category, part_time=False)
    settlements = run_settlements(request, contract.ccnl)
    payment = resolve_payment(request)
    kind = payment.run_id.kind
    request, change = split_month(request, contract.ccnl, kind)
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
    withholding = schedule.position(payment, request.opening_state.cash.paid_runs)
    proration = with_level_hours(
        run_proration(request, contract.ccnl, kind, worker_category),
        request,
        contract,
        worker_category,
        repo,
    )
    regular_chain = (
        chain if proration.hourly is None else proration.hourly.recurring(chain)
    )
    upcoming_gross = upcoming_recurring_gross(
        regular_chain,
        withholding.upcoming,
        request.employment_period,
        month_accrual_rule(contract.ccnl, worker_category),
        request.work_pattern,
        contract.ccnl.parameters.fourteenth_prior_extra_offset,
        request.prior_extra_month_amount,
        paid_days(request),
        extra_months=advance_schedules(
            contract.ccnl, payment.run_id.year, competence, request.employment_period
        ),
    )
    accrual = run_accrual(request, contract.ccnl, competence)
    if proration.hourly is not None:
        upcoming_gross += upcoming_percentages(
            contract.ccnl,
            chain,
            competence,
            worked_slots(withholding.upcoming, request.work_pattern),
            request.contract_type,
            request.roles,
        )
    chain = proration.apply(
        _apply_extra_month_policy(
            run_month_pay(
                chain, contract.ccnl, request, kind, run_fraction(accrual), competence
            ),
            kind,
            run_fraction(accrual),
        )
    )
    if payment.run_id.kind in {"regular", "termination"} and proration.posts_pay:
        chain = pay_stated_hours(chain, request, proration, competence)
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
            absence_pay(chain, contract.ccnl, request, competence, regular_chain, repo),
            rates_of(contract.ccnl.parameters, request.employment_period),
            competence,
            request.held_roles,
            request.presence_days,
            request.site_presence_days,
            ferie_days_taken(request.events),
            eligible_days=request.allowance_eligible_days,
            tabellare=full_time.base,
            week_days=request.full_time_week_days,
            duty_days=request.cash_duty_days,
            level=contract.level.code,
            qualifying_days=request.qualifying_presence_days,
            day_fraction=presence_shares(
                contract.ccnl.parameters.presence_part_time_proration, request
            )[1],
        )
    return _remember_completion(
        RunContext(
            request=request,
            defaulted_subsector=defaulted_subsector,
            defaulted_week=defaulted_week,
            public_regime_notice=public_regime_notice,
            tfr_only_pay=tfr_only_pay(chain, contract.ccnl.meta),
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
                gross_ytd=request.opening_state.cash.earnings.gross,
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
            qualified_chain=qualified_chain(request, contract, worker_category),
        ),
        completed,
    )
