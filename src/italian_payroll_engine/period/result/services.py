"""Assembly of a period result: totals, closing state, checks and report."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.public.rules import public_payer
from italian_payroll_engine.assurance.limitation.services import run_limitations
from italian_payroll_engine.assurance.rule_source.services import (
    missing_source_issues,
    run_rule_sources,
    weakest_by_capability,
)
from italian_payroll_engine.assurance.ruleset.services import run_rulesets
from italian_payroll_engine.balance.closing.services import RunOutcome, closing_state
from italian_payroll_engine.capability.registry.services import (
    capability_report,
    case_facts,
)
from italian_payroll_engine.compensation.allowance.validators import (
    allowance_payment_notices,
)
from italian_payroll_engine.compensation.entry.absences.rules import entry_absences
from italian_payroll_engine.compensation.home_work.validators import home_work_issues
from italian_payroll_engine.compensation.meal.contribution.services import (
    contribution_issue,
)
from italian_payroll_engine.compensation.meal.services import meal_benefit_issue
from italian_payroll_engine.compensation.proration.holiday.validators import (
    paid_holiday_issue,
)
from italian_payroll_engine.compensation.renewal_minimum.services import renewal_minimum
from italian_payroll_engine.compensation.service_percentage.validators import (
    service_percentage_issues,
)
from italian_payroll_engine.contribution.additional_ivs.rules import (
    MONTHLY_COMPONENT,
    SETTLEMENT_COMPONENT,
)
from italian_payroll_engine.contribution.additional_ivs.services import (
    additional_ivs_issue,
)
from italian_payroll_engine.contribution.base.other_employment.services import (
    other_employers_issue,
)
from italian_payroll_engine.contribution.minimum_base.notice.services import (
    minimum_base_issues,
)
from italian_payroll_engine.contribution.naspi.services import naspi_issue
from italian_payroll_engine.contribution.occupational_fund.services import (
    occupational_fund,
)
from italian_payroll_engine.contribution.rate.rules import category_rate_issue
from italian_payroll_engine.decision.models import CalculationIssue
from italian_payroll_engine.decision.rules import with_open_facts
from italian_payroll_engine.employment.fact.category.rules import (
    once_per_category,
    pay_category_issue,
)
from italian_payroll_engine.employment.fact.services import fact_issues
from italian_payroll_engine.extra_month.balance.services import run_windows
from italian_payroll_engine.extra_month.decision.services import (
    accrual_issue,
    run_accruals,
)
from italian_payroll_engine.extra_month.insurer.services import recorded_ratei
from italian_payroll_engine.extra_month.liquidation.rules import exit_notice
from italian_payroll_engine.extra_month.liquidation.services import settlement_issues
from italian_payroll_engine.extra_month.progress.services import (
    run_extra_month_progress,
)
from italian_payroll_engine.extra_month.reduced_pay.validators import reduced_pay_issue
from italian_payroll_engine.fund.contractual.deferral.rules import deferral_issue
from italian_payroll_engine.fund.health.run.services import run_funds
from italian_payroll_engine.fund.solidarity.coverage.rules import (
    solidarity_coverage_issue,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _sum_ledger
from italian_payroll_engine.pension_fund.decision.services import pension_fund_issue
from italian_payroll_engine.period.payslip.services import run_facts
from italian_payroll_engine.period.result.rules import (
    employer_cost,
    recovered_advances,
)
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.personal_withholding.foreign.services import (
    foreign_salary_issue,
)
from italian_payroll_engine.provenance.statute.services import income_tax_citation
from italian_payroll_engine.reconciliation.validators import check_period
from italian_payroll_engine.seniority.promotion.services import seniority_issues
from italian_payroll_engine.severance.revaluation.services import tfr_revaluation_issues
from italian_payroll_engine.termination.notice.deferral.rules import notice_spans
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown
from italian_payroll_engine.variable_pay.project.rules import project_issue
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.posting.services import RunCredits, RunPostings
    from italian_payroll_engine.period.step.services import (
        RunAmounts,
        RunEvents,
    )

_ZERO = Decimal(0)
#: Components of the additional 1% IVS the competence year accumulates.
_ADDITIONAL_IVS = frozenset({MONTHLY_COMPONENT, SETTLEMENT_COMPONENT})


def _closing(
    ctx: RunContext,
    events: RunEvents,
    amounts: RunAmounts,
    recoveries: RunCredits,
    posted: RunPostings,
) -> PeriodState:
    return closing_state(
        ctx.opening,
        RunOutcome(
            tax_year=ctx.fiscal_year,
            conguaglio=ctx.takes_last_slot,
            payment=ctx.payment,
            entries=posted.entries,
            period_inps_base=amounts.inps_base(
                ctx.monthly_gross + events.totals.inps_base
            ),
            amounts=posted.amounts,
            events=events.totals,
            somma_esente=recoveries.somma,
            recovery_plan=amounts.recovery_plan,
            carried=recoveries.carried.remaining,
            shortfall=posted.capped.shortfall,
            deferred=posted.deferred.remaining,
            personal_withholdings=posted.personal.withheld,
            form730=posted.form730.carried,
            additional_ivs=sum(
                (
                    c.amount
                    for c in amounts.contribution_breakdown.components
                    if c.name in _ADDITIONAL_IVS
                ),
                _ZERO,
            ),
            history_known=_chainable(ctx),
            employment_spells=ctx.employment_spells,
            entry_absences=entry_absences(ctx),
            uncomputed=ctx.request.uncovered_runs,
            windows=recorded_ratei(ctx, run_windows(ctx), events.totals.insurer_ratei),
            notice_spans=notice_spans(ctx),
            tfr_advances=events.totals.tfr_advances,
            net_pay_debt=posted.net_pay_debt.carried,
        ),
    )


def _chainable(ctx: RunContext) -> bool:
    """Return whether a later run can open with the closing state of the run.

    Not when the opening history is missing or the conguaglio has no
    residence for the surtax (D.Lgs. 446/1997 art. 50 c. 4;
    D.Lgs. 360/1998 art. 1 cc. 4-5).

    Returns:
        ``False`` when the closing state misses part of the history.
    """
    request = ctx.request
    residence_unknown = request.regione is None or request.comune_belfiore is None
    surtax_undetermined = ctx.conguaglio and ctx.withholding_agent and residence_unknown
    return ctx.opening_issue is None and not surtax_undetermined


def _benefits(events: RunEvents, entries: tuple[LedgerEntry, ...]) -> BenefitBreakdown:
    return BenefitBreakdown(
        value=_sum_ledger(entries, AccountKind.NON_CASH_BENEFITS),
        cash=_ZERO,
        irpef_base=events.totals.fringe_irpef,
        inps_base=events.totals.fringe_inps,
        employer_cost=_sum_ledger(entries, AccountKind.NON_CASH_BENEFITS),
    )


def _input_issues(
    ctx: RunContext, events: RunEvents, amounts: RunAmounts
) -> tuple[CalculationIssue, ...]:
    """Return the issues of the facts and rules the run read.

    Returns:
        The issues of the facts, the amounts, the opening state, the TFR
        revaluation and the renewal regime, in the order below, when raised.
    """
    ivs = amounts.ivs_ceiling
    base = amounts.inps_base(ctx.monthly_gross + events.totals.inps_base)
    issues = (
        pay_category_issue(ctx.contract.ccnl, ctx.worker_category),
        category_rate_issue(
            ctx.contract.year_rules, ctx.request.contract_type, ctx.worker_category
        ),
        *seniority_issues(ctx),
        *fact_issues(ctx),
        pension_fund_issue(ctx),
        deferral_issue(ctx),
        accrual_issue(ctx),
        ctx.proration.issue(),
        paid_holiday_issue(ctx),
        *service_percentage_issues(ctx),
        *home_work_issues(ctx),
        meal_benefit_issue(ctx),
        foreign_salary_issue(ctx),
        contribution_issue(ctx),
        project_issue(ctx),
        *minimum_base_issues(ctx, amounts.minimum_base),
        naspi_issue(ctx),
        None if ivs is None else ivs.issue(),
        additional_ivs_issue(ctx),
        ctx.opening_issue,
        other_employers_issue(ctx, base),
        solidarity_coverage_issue(ctx),
    )
    raised = tuple(issue for issue in issues if issue is not None)
    renewal = renewal_minimum(ctx)
    return (
        raised
        + settlement_issues(ctx.request, ctx.contract.ccnl, ctx.settlements)
        + exit_notice(ctx.request, ctx.contract.ccnl)
        + allowance_payment_notices(ctx.chain, ctx.request.roles)
        + (
            (notice,)
            if (notice := reduced_pay_issue(ctx.request, ctx.contract.ccnl))
            else ()
        )
        + tfr_revaluation_issues(ctx)
        + (() if renewal is None else renewal.issues)
        + run_funds(ctx).issues
    )


def _result(
    ctx: RunContext,
    events: RunEvents,
    amounts: RunAmounts,
    recoveries: RunCredits,
    posted: RunPostings,
    decisions: tuple[CalculationDecision, ...],
    bundle_version: str | None,
) -> PeriodResult:
    entries = posted.entries
    somma, carried, capped = recoveries.somma, recoveries.carried, posted.capped
    closing = _closing(ctx, events, amounts, recoveries, posted)
    all_decisions = (
        decisions
        + somma.decisions
        + carried.decisions
        + capped.decisions
        + posted.deferred.decisions
        + posted.form730.decisions
        + posted.personal.decisions
        + posted.net_pay_debt.decisions
    )
    executed = events.totals.executed_features
    sources = run_rule_sources(ctx, all_decisions, executed)
    report = capability_report(
        ctx.contract.catalog,
        all_decisions,
        executed,
        case_facts(ctx),
        ctx.fiscal_year,
        weakest_by_capability(sources),
    )
    issues = once_per_category(
        events.totals.issues
        + posted.amounts.surtax.issues
        + posted.amounts.issues
        + somma.issues
        + capped.issues
        + posted.deferred.issues
        + posted.form730.issues
        + posted.personal.issues
        + posted.net_pay_debt.issues
        + _input_issues(ctx, events, amounts)
        + missing_source_issues(sources)
    )
    limitations, issues = run_limitations(ctx, report, events.totals, issues)
    fund = occupational_fund(ctx)
    payment_year = ctx.request.payment_date.year
    tax = amounts.tax_computation
    recovered = recovered_advances(
        entries,
        ctx.resolver,
        ctx.policy_context,
        own_family_allowance=public_payer(ctx) is not None
        or ctx.request.employer.cuaf_exemption is True,
    )
    return PeriodResult(
        period_id=ctx.request.period_id,
        payment_date=ctx.request.payment_date,
        period_gross=_sum_ledger(entries, AccountKind.CASH_EARNINGS),
        period_net=run_net(entries),
        period_employer_cost=employer_cost(
            entries,
            recovered=recovered,
            occupational_tfr=bool(fund and fund.tfr_employer),
        ),
        recovered_advances=recovered,
        unpaid_absence_deduction=_sum_ledger(entries, AccountKind.EMPLOYEE_DEDUCTIONS),
        closing_state=closing,
        pay_items=posted.pay_items + events.items + somma.items + carried.items,
        ledger_entries=entries,
        capability_report=report,
        contribution_breakdown=amounts.contribution_breakdown,
        tax_computation=replace(
            tax,
            components=tuple(
                replace(item, fonte=income_tax_citation(item.fonte, payment_year))
                for item in tax.components
            ),
        ),
        benefit_breakdown=_benefits(events, entries),
        run=ctx.request.run,
        bundle_version=bundle_version,
        issues=tuple(
            replace(issue, message=income_tax_citation(issue.message, payment_year))
            for issue in issues
        ),
        decisions=with_open_facts(all_decisions, issues),
        rulesets=run_rulesets(ctx, sources),
        limitations=limitations,
        extra_months=run_extra_month_progress(ctx),
        net_pay_debt=posted.net_pay_debt.residual,
    )


def assemble_result(
    ctx: RunContext,
    events: RunEvents,
    amounts: RunAmounts,
    recoveries: RunCredits,
    posted: RunPostings,
    decisions: tuple[CalculationDecision, ...],
    bundle_version: str | None,
) -> PeriodResult:
    """Build the period result of the run and check it.

    Returns:
        The result, once every reconciliation invariant holds.
    """
    result = _result(
        ctx, events, amounts, recoveries, posted, decisions, bundle_version
    )
    facts = run_facts(
        ctx.request,
        ctx.contract.year_rules,
        ivs_ceiling_applies=(
            amounts.ivs_ceiling is not None and amounts.ivs_ceiling.applies
        ),
        pdr_cap=ctx.var_pay_rules.pdr.max_amount,
        accruals=run_accruals(ctx),
        projected_taxable=posted.amounts.projected_taxable,
        withholding_agent=ctx.withholding_agent,
    )
    check_period(result, ctx.opening, facts)
    return result
