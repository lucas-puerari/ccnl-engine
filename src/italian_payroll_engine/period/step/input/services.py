"""Inputs of the run steps: the variable events and the amounts input."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.amount.types import PublicTerms, _AmountsInput
from italian_payroll_engine.apprenticeship.completion.rules import (
    contribution_contract_of,
)
from italian_payroll_engine.balance.obligation.models import (
    TRATTAMENTO_RECOVERY,
    ULTERIORE_RECOVERY,
)
from italian_payroll_engine.compensation.hourly.inclusive.rules import (
    inclusive_tfr_excluded,
)
from italian_payroll_engine.compensation.meal.services import meal_benefit
from italian_payroll_engine.compensation.meal.site.rules import site_meal_exempt
from italian_payroll_engine.compensation.polling_duty.rules import polling_duty_terms
from italian_payroll_engine.contribution.additional_ivs.services import (
    additional_ivs_position,
)
from italian_payroll_engine.contribution.domestic.services import _domestic_hourly_rate
from italian_payroll_engine.contribution.enam.services import enam_stipendio
from italian_payroll_engine.contribution.fpls.services import fpls_days
from italian_payroll_engine.contribution.occupational_fund.services import (
    occupational_fund,
    occupational_terms,
)
from italian_payroll_engine.contribution.special_fund.services import uplift_excluded
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.employment.spell.models import (
    spell_days,
    unpaid_days_between,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation.services import _process_events
from italian_payroll_engine.event.facade import FringeEvent
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.family.child.rules import children_within_income_limit
from italian_payroll_engine.family.inputs import DependentRelationship
from italian_payroll_engine.fund.assistance.policies import assistance_terms
from italian_payroll_engine.fund.contractual.rules import contractual_run
from italian_payroll_engine.fund.health.rules import event_cassa_share
from italian_payroll_engine.fund.solidarity.coverage.rules import (
    covered_fund,
    permanent_amount,
)
from italian_payroll_engine.irpef.position.models import FiscalPosition
from italian_payroll_engine.irpef.prior.rules import conguaglio_intake
from italian_payroll_engine.leave.services import leave_terms
from italian_payroll_engine.leave.term.models import TermLeaveDates
from italian_payroll_engine.pay_item.services import _hours_value
from italian_payroll_engine.pension_fund.decision.services import (
    pension_terms,
    with_run_pay,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.context.request.window_terms.services import (
    window_chains,
)
from italian_payroll_engine.period.step.input.projection.services import (
    upcoming_adjustments,
)
from italian_payroll_engine.period.step.input.terms.services import (
    availability_terms,
    event_hourly_terms,
    presence_terms,
    standby_terms,
    stretch_terms,
    travel_terms,
)
from italian_payroll_engine.regime.nurse.rules import NurseOvertimeBasis, nurse_regime
from italian_payroll_engine.regime.requirement.rules import worker_facts_of
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.severance.extra.rules import extra_tfr_quota
from italian_payroll_engine.severance.provision.services import tfr_treasury_fund
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.termination.notice.services import notice_terms
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.project.rules import capped_project_events
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    ReinstatementTerms,
)
from italian_payroll_engine.working_time.agile.rules import check_agile_claims
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.family.models import FamilyDeductionRules
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.surtax.models import SurtaxRules
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan

__all__ = ["amounts_input", "variable_events"]

#: Fact that leaves the children condition of the fringe threshold unknown.
OWN_INCOME = "own_income"


def variable_events(
    ctx: RunContext,
) -> tuple[_EventTotals, tuple[PayItem, ...], tuple[LedgerEntry, ...]]:
    """Post the variable events of the run.

    Returns:
        The event totals, and the items and entries of the events.
    """
    request, opening, var_pay = ctx.request, ctx.opening, ctx.var_pay_rules
    check_agile_claims(
        ctx.contract.ccnl.work_rules, request.agile_work_days, request.events
    )
    nurse, facts = nurse_regime(
        ctx.contract.ccnl.parameters,
        var_pay.nurse_overtime,
        request,
        worker_facts_of(
            request, ctx.withholding_agent, ctx.contract.year_rules.irpef_brackets
        ),
    )
    events = (*capped_project_events(ctx), *meal_benefit(ctx))
    employment, contract = request.employment_period, request.contract_type
    base_ctx = _EventHandlerCtx(
        evt_id="",
        cp=ctx.cp,
        payment_date=ctx.contract.tctx.payment,
        resolver=ctx.resolver,
        context=ctx.policy_context,
        fringe_threshold=fringe_threshold_of(
            var_pay.fringe_benefit,
            var_pay.year,
            with_children=_children_within_limit(ctx),
            missing_fact=None if request.family_composition is None else OWN_INCOME,
        ),
        cumulative_fringe=opening.cash.fringe.value,
        cumulative_taxed=opening.cash.fringe.taxed,
        pdr_income_ceiling=ctx.var_pay_rules.pdr.income_ceiling,
        rinnovo_regime=ctx.var_pay_rules.rinnovo,
        work_time_regime=ctx.var_pay_rules.notte_festivi_turni,
        work_time_cap=opening.cash.work_time_regime,
        worker_facts=facts,
        nurse_overtime_regime=nurse,
        nurse_overtime_basis=NurseOvertimeBasis(ctx.nurse_overtime_rate),
        overtime_bands=CCNLOvertimeBands.of_run(ctx),
        hourly=event_hourly_terms(ctx),
        sickness=sickness_terms(ctx),
        insured=insured_terms(ctx),
        travel_allowance=var_pay.travel_allowance,
        standby=standby_terms(ctx),
        availability=availability_terms(ctx),
        presence=presence_terms(ctx),
        ccnl_travel=travel_terms(ctx),
        leave=leave_terms(ctx),
        fixed_term_leave=TermLeaveDates(
            None if employment is None else employment.started_on, contract
        )
        if isinstance(contract, FixedTerm)
        else None,
        notice=notice_terms(ctx),
        polling_duty=polling_duty_terms(ctx),
        cassa_edile_share=event_cassa_share(ctx),
        substitute_room=ctx.substitute_room,
        stretched=stretch_terms(ctx),
        backpay=ReinstatementTerms(
            ctx.contract.ccnl,
            ctx.contract.level,
            part_time_ratio(ctx.request) or Decimal(1),
            request.held_roles,
            request.seniority,
            request.level_started_on,
            request.category,
            ctx.contract.tctx.pay,
        ),
    )
    return _process_events(events, base_ctx, ctx.run_id, ctx.contract.date_ctx)


def _children_within_limit(ctx: RunContext) -> bool | None:
    """Return whether a child of the family is within the limit of art. 12 c. 2.

    Only a run with a fringe benefit loads the art. 12 rules.

    Returns:
        ``None`` without a fringe benefit or a family composition, or with a
        child of unknown income and none within the limit; ``False`` without one.
    """
    family, events = ctx.request.family_composition, ctx.request.events
    if family is None or not any(isinstance(e, FringeEvent) for e in events):
        return None
    children = [
        d for d in family.dependents if d.relationship is DependentRelationship.CHILD
    ]
    if not children:
        return False
    rules = ctx.repo.load_family_deduction_rules(ctx.fiscal_year)
    return children_within_income_limit(children, rules.children, ctx.fiscal_year)


def _public_terms(ctx: RunContext, totals: _EventTotals) -> PublicTerms:
    """Return what the contributions of a public employee depend on.

    Returns:
        The regime, the ASV, the ENAM stipendio and the special fund.
    """
    stated = ctx.request.employer.public_life_insurance
    fixed = ctx.contract.ccnl.meta.public_life_insurance
    return PublicTerms(
        end_of_service=ctx.request.public_end_of_service,
        tfr_only_pay=ctx.tfr_only_pay,
        tfr_only_lost=totals.tfr_only_lost,
        regime_notice=ctx.public_regime_notice,
        life_insurance=fixed if stated is None else stated,
        enam_stipendio=enam_stipendio(ctx),
        special_fund=ctx.contract.ccnl.parameters.special_pension_fund,
        uplift_excluded=uplift_excluded(ctx),
    )


def _recovery_plans(
    ctx: RunContext, fiscal_year: int
) -> tuple[RecoveryPlan | None, RecoveryPlan | None]:
    """Return the recovery plans of the trattamento and the ulteriore.

    Returns:
        The plans of the tax year, the trattamento's first.
    """
    obligations = ctx.opening.cash.obligations
    return (
        obligations.recovery_of(fiscal_year, TRATTAMENTO_RECOVERY),
        obligations.recovery_of(fiscal_year, ULTERIORE_RECOVERY),
    )


def _sick_pay_regime(ctx: RunContext) -> str | None:
    """Return the INPS sick-pay regime the CCNL names for its workers.

    Returns:
        ``work_rules.sickness_rules.inps_regime`` when its employers pay an
        additional contribution; ``None`` without it.
    """
    work = ctx.contract.ccnl.work_rules
    sickness = None if work is None else work.sickness_rules
    regime = None if sickness is None else sickness.inps_regime
    if regime is None:
        return None
    rates = ctx.repo.load_sick_pay_rates()
    named = next((r for r in rates.regimes if r.id == regime), None)
    return regime if named is None or named.additional_contribution else None


def amounts_input(
    ctx: RunContext,
    totals: _EventTotals,
    surtax_rules: SurtaxRules | None,
    family_rules: FamilyDeductionRules | None,
    *,
    ivs_ceiling_applies: bool,
    inps_minimum: Decimal | None = None,  # None when not determined
) -> _AmountsInput:
    """Gather what the amounts of the run are computed from.

    Returns:
        The input of the amounts computation.
    """
    request, contract, fiscal_year = ctx.request, ctx.contract, ctx.fiscal_year
    trattamento, ulteriore = _recovery_plans(ctx, fiscal_year)
    exempt = site_meal_exempt(ctx)
    intake = conguaglio_intake(
        request.current_year,
        ctx.employment_spells,
        conguaglio=ctx.conguaglio,
        settled=ctx.opening.cash.conguaglio is not None,
    )
    upcoming_elements, upcoming_substitute = upcoming_adjustments(ctx)
    home_ern, home_tfr, home_employer = _home_pension_bases(ctx)
    return _AmountsInput(
        home_pension_ern_base=home_ern,
        home_pension_employer_rate=home_employer,
        home_pension_tfr_amount=home_tfr,
        upcoming_elements=upcoming_elements,
        upcoming_substitute=upcoming_substitute,
        substitute_pay=(
            totals.renewal_taxed
            + totals.work_time_cap_used
            + totals.nurse_overtime_taxed
        ),
        monthly_gross=ctx.monthly_gross,
        in_kind=ctx.chain.in_kind_total,
        tfr_excluded=inclusive_tfr_excluded(
            ctx.chain, ctx.proration, ctx.regular_chain
        ),
        event_inps_base=totals.inps_base - exempt,
        event_tfr_base=totals.tfr_base,
        event_irpef_base=totals.irpef_base - exempt,
        event_separate_base=totals.separate_irpef_base,
        event_apart_inps_base=totals.apart_inps_base,
        event_figurative_pay=totals.figurative_pay,
        event_substitute_base=totals.substitute_base,
        opening=ctx.opening.cash,
        ytd_inps_base=ctx.ytd_inps_base,
        withholding=ctx.withholding,
        upcoming_gross=ctx.upcoming_gross,
        rules=contract.year_rules,
        contract_type=contribution_contract_of(ctx),
        category=ctx.worker_category,
        surtax_rules=surtax_rules,
        position=FiscalPosition(
            request.regione,
            request.comune_belfiore,
            request.family_composition,
            intake.facts,
        ),
        family_deduction_rules=family_rules,
        impatriati=request.impatriati,
        ivs_ceiling_applies=ivs_ceiling_applies,
        inps_minimum=inps_minimum,
        pdr_rules=ctx.var_pay_rules.pdr,
        weekly_hours=_hours_value(request.weekly_hours),
        contributable_hours=_contributable_hours(request),
        domestic_hourly_rate=_domestic_rate(ctx),
        eligible_work_days=spell_days(intake.spells),
        fixed_term_in_year=any(s.fixed_term for s in ctx.employment_spells),
        extra_tfr_quota=extra_tfr_quota(ctx),
        period_days=_period_days(ctx),
        fpls_days=fpls_days(ctx),
        recovery_plan=trattamento,
        ulteriore_plan=ulteriore,
        installment_run=ctx.installment_run,
        withholding_agent=ctx.withholding_agent,
        pension=with_run_pay(
            ctx,
            totals,
            pension_terms(ctx, totals.irpef_base + totals.paid_sick_gap),
            window_chains(ctx),
        ),
        contractual_fund=contractual_run(ctx),
        conguaglio=ctx.conguaglio,
        surtax_obligations=ctx.opening.cash.obligations.surtax,
        run_month=contract.tctx.payment.month,
        run_kind=ctx.run_kind,
        foreign_taxes=request.prior_year.foreign_taxes,
        deferred_irpef=ctx.opening.cash.obligations.deferred_irpef(ctx.fiscal_year),
        prior=intake.prior,
        additional_ivs=additional_ivs_position(ctx),
        tfr_treasury_fund=tfr_treasury_fund(ctx),
        public=_public_terms(ctx, totals),
        assistance=assistance_terms(contract.ccnl, contract.tctx.competence),
        occupational_fund=occupational_fund(ctx),
        occupational_pension_fraction=occupational_terms(ctx),
        solidarity_fund=covered_fund(ctx),
        solidarity_fixed=permanent_amount(ctx),
        sick_pay_regime=_sick_pay_regime(ctx),
    )


def _home_pension_bases(
    ctx: RunContext,
) -> tuple[Decimal | None, Decimal | None, Decimal | None]:
    """Return the ERN tariff and fund-bound substitute for an enrolled cohort.

    Returns:
        ERN tariff base, substitute transfer and employer rate, or none.

    Raises:
        InvalidInputError: When the caller omits its ERN-only tariff or
            attempts to enrol without transferring the required substitute.
    """
    request = ctx.request
    rules = ctx.contract.ccnl.parameters.home_work
    if (
        rules is None
        or rules.pre_1993_pension_role is None
        or rules.pre_1993_pension_role not in (request.roles or frozenset())
        or not isinstance(request.pension_fund, PensionFundEnrolment)
    ):
        return None, None, None
    if not request.pension_fund.tfr_to_fund:
        msg = "enrolled home-worker cohort must transfer its TFR substitute"
        raise InvalidInputError(
            msg,
            field="Employment.pension_fund.tfr_to_fund",
            feature="pension_fund_contribution",
        )
    if request.pension_fund.tfr_share != 1:
        msg = (
            "home-worker cohort transfers its stated ERN-based amount, "
            "not a TFR fraction"
        )
        raise InvalidInputError(
            msg,
            field="Employment.pension_fund.tfr_share",
            feature="pension_fund_contribution",
        )
    facts = request.home_work
    if facts is None or facts.ern_tariff_pay is None:
        msg = "ERN-only tariff must be stated for this pension cohort"
        raise InvalidInputError(
            msg,
            field="PeriodFacts.home_work.ern_tariff_pay",
            feature="pension_fund_contribution",
        )
    share = rules.pre_1993_pension_tfr_share
    rate = rules.pre_1993_pension_employer_rate
    employer = None if rate is None else rate.value_at(ctx.contract.tctx.competence)
    if share is None:
        return facts.ern_tariff_pay, None, employer
    return facts.ern_tariff_pay, facts.ern_tariff_pay * share, employer


def _domestic_rate(ctx: RunContext) -> Decimal | None:
    """Return the hourly rate a domestic CCNL bands its contributions on.

    Returns:
        The rate of the regular monthly pay, benefits in kind included,
        ``None`` outside domestic work.
    """
    contract = ctx.contract
    return _domestic_hourly_rate(
        contract.ccnl,
        contract.year_rules,
        ctx.regular_gross + ctx.regular_chain.in_kind_total,
        _hours_value(ctx.request.weekly_hours),
        contract.tctx.competence,
    )


def _contributable_hours(request: PeriodCalculationRequest) -> Decimal | None:
    """Return the contributable hours of a domestic run, if stated.

    Returns:
        The value of the request's contributable hours, or ``None``.
    """
    hours = request.contributable_hours
    return None if hours is None else hours.value


def _period_days(ctx: RunContext) -> int:
    """Return the days of the pay period the deductions are proportioned to.

    Art. 23 c. 2 lett. a) DPR 600/1973: deductions "rapportate al periodo
    stesso", counting employed paid calendar days of the regular run.

    Returns:
        Zero for a run that is not a regular month: it takes no deduction.
    """
    if ctx.run_kind is not RunKind.REGULAR:
        return 0
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    first = date(year, month, 1)
    last = date(year, month, calendar.monthrange(year, month)[1])
    period, spells = ctx.request.employment_period, ctx.employment_spells
    if period is not None:
        first = max(first, period.started_on)
        last = last if period.ended_on is None else min(last, period.ended_on)
    return max(0, (last - first).days + 1 - unpaid_days_between(spells, first, last))
