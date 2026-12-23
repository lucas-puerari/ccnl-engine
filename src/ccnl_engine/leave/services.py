"""Leave of one run: accrual of its month, leave taken, residual paid.

The stage reads the leave account of the opening state and returns the
account the closing state carries, in one fixed order:

1. a regular run credits its competence month
   (:func:`~ccnl_engine.leave.accrual.rules.accrue_month`), when the CCNL
   states an accrual;
2. each :class:`~ccnl_engine.leave.inputs.LeaveTakenEvent` of the run
   consumes its bucket;
3. the permits and the banked overtime left at their deadline are paid;
4. the run that closes the employment pays the residual
   (:func:`~ccnl_engine.leave.settlement.services.settle_leave`).

A run closes once: its month is credited and its residual paid once.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.insured.accrual.rules import unaccrued_days
from ccnl_engine.apprenticeship.progress.rules import request_half
from ccnl_engine.compensation.element.indemnity import indemnity_allowances
from ccnl_engine.compensation.presence.rules import ferie_day_rate
from ccnl_engine.compensation.service_percentage.policies import service_percentage
from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from ccnl_engine.employment.apprentice.inputs import Apprentice, ApprenticeshipProgramme
from ccnl_engine.employment.full_time.rules import part_time_ratio
from ccnl_engine.employment.inputs import FixedTerm, Permanent
from ccnl_engine.leave.accrual.abolished.rules import festivities_served
from ccnl_engine.leave.accrual.absence.services import month_absences
from ccnl_engine.leave.accrual.models import AccrualFacts
from ccnl_engine.leave.accrual.patron import patron_permit_day
from ccnl_engine.leave.accrual.rules import accrue_month, month_service
from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.leave.bank.services import accrue_banked, bank_payout
from ccnl_engine.leave.deadline.rules import carries_permits, lapsing_year
from ccnl_engine.leave.flexibility.services import (
    accrue_weeks,
    flexibility_payout,
    flexibility_premiums,
)
from ccnl_engine.leave.handlers import LeaveTerms
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.leave.run.models import RunLeave
from ccnl_engine.leave.settlement.models import (
    PERMIT_DEADLINE,
    LeaveSettlement,
    SettlementTerms,
)
from ccnl_engine.leave.settlement.rounding import rounded_ferie
from ccnl_engine.leave.settlement.services import settle_leave
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind
from ccnl_engine.seniority.services import seniority_months_at
from ccnl_engine.variable_pay.reflection.services import run_pay_share
from ccnl_engine.working_time.overtime.policies import CCNLOvertimeBands

if TYPE_CHECKING:
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.period.context.services import RunContext

__all__ = ["RunLeave", "leave_terms", "run_leave"]


def leave_rules(ctx: RunContext) -> LeaveRules | None:
    """Return the leave rules of the CCNL of the run.

    Returns:
        The rules, ``None`` when the CCNL file has none.
    """
    work = ctx.contract.ccnl.work_rules
    return None if work is None else work.leave_rules


def leave_terms(ctx: RunContext) -> LeaveTerms:
    """Return the leave rules of the run with the ruleset they come from.

    Returns:
        The terms the leave handler and the settlement read.
    """
    bands = CCNLOvertimeBands.of(ctx.contract.ccnl, ctx.contract.tctx.competence.year)
    ratio = part_time_ratio(ctx.request)
    request = ctx.request
    spec = service_percentage(ctx.contract.ccnl, request.roles, request.level_code)
    apart = frozenset() if spec is None else frozenset({LeaveBucket.GIORNATE_PERMESSO})
    return LeaveTerms(leave_rules(ctx), bands.ruleset, bands.version, ratio, apart)


def _accrual_facts(ctx: RunContext) -> AccrualFacts:
    """Return the facts the accrual of the run's month reads.

    Returns:
        The days served, the employer size, the hire date, the seniority,
        the part-time ratio, the full-time week and the patron day of the
        run.
    """
    request = ctx.request
    absences = [e for e in request.events if isinstance(e, AbsenceEvent)]
    # An extraordinary leave, a recall, an unpaid parental leave accrue no leave.
    suspended = frozenset(
        day for event in absences if event.suspends_accrual for day in event.days
    ) | unaccrued_days(request.events, ctx.contract.ccnl)
    month, period = request.period_id, request.employment_period
    week = request.full_time_weekly_hours
    known = all(e.suspends_accrual is not None for e in absences)
    competence = ctx.contract.tctx.competence
    unpaid = month_absences(ctx, suspended)
    return AccrualFacts(
        year=month.year,
        month=month.month,
        service=month_service(month.year, month.month, period, suspended, known=known),
        employment=month_service(
            month.year, month.month, period, frozenset(), known=True
        ),
        unpaid_share=unpaid.share,
        festivities=festivities_served(competence, period, unpaid.whole | suspended),
        headcount=request.employer.headcount.value,
        hired_on=None if period is None else period.started_on,
        seniority_months=seniority_months_at(
            request.seniority, ctx.contract.tctx.competence
        ),
        part_time_ratio=part_time_ratio(ctx.request),
        full_time_week=None if week is None else week.value,
        subsector=request.employer.subsector,
        qualifying_shifts=request.qualifying_shifts,
        weekly_shifts=request.weekly_shifts,
        roles=request.roles,
        entry_pay=isinstance(request.contract_type, Permanent)
        and request.contract_type.entry_pay,
        seasonal_term=request.contract_type.seasonal_or_peak
        if isinstance(request.contract_type, FixedTerm)
        else False,
        apprentice_half=request_half(ctx.contract.ccnl, request),
        apprenticeship_over=ctx.completed_apprentice is not None,
        first_level=isinstance(request.contract_type, Apprentice)
        and request.contract_type.programme is ApprenticeshipProgramme.FIRST_LEVEL,
        patron=patron_permit_day(
            ctx.contract.ccnl.parameters.employer_options,
            request.employer,
            ctx.contract.tctx.competence,
            period,
            suspended,
        ),
    )


def _settlement_terms(ctx: RunContext, terms: LeaveTerms) -> SettlementTerms:
    ccnl, competence = ctx.contract.ccnl, ctx.contract.tctx.competence
    period = ctx.request.employment_period
    divisor = ccnl.parameters.hourly_divisor.period_at(competence)
    chain = ctx.regular_chain
    monthly = chain.base + chain.seniority + indemnity_allowances(chain)
    return SettlementTerms(
        leave=terms,
        monthly_pay=money(monthly + run_pay_share(ctx)),
        hourly_divisor=None if divisor is None else divisor.value,
        hourly_pay_elements=ctx.request.hourly_pay_elements,
        part_time_ratio=part_time_ratio(ctx.request),
        competence_period=ctx.cp,
        payment_date=ctx.contract.tctx.payment,
        tag=ctx.run_id,
        resolver=ctx.resolver,
        context=ctx.policy_context,
        premiums=flexibility_premiums(ccnl, terms.rules, competence),
        ferie_day_extra=ferie_day_rate(
            ccnl.parameters.daily_presence_allowances,
            competence,
            ctx.request.roles or frozenset(),
        ),
        recover_excess=None if period is None else period.recover_excess_ferie,
    )


def run_leave(ctx: RunContext) -> RunLeave:
    """Accrue the month, take the leave of the run and pay the residual.

    Returns:
        The leave account after the run, with the indemnity of a run that
        closes the employment.
    """
    account = ctx.opening.accrual.leave
    terms = leave_terms(ctx)
    rules = terms.rules
    if ctx.run_kind is RunKind.REGULAR and rules is not None and rules.buckets:
        account = accrue_month(account, rules, _accrual_facts(ctx))
        account = accrue_banked(account, rules, ctx.request.events)
    month = ctx.request.employer.flexibility_programme_month
    if rules is not None and rules.flexibility is not None:
        account = accrue_weeks(account, rules.flexibility, ctx.request.events, month)
    for event in ctx.request.events:
        if isinstance(event, LeaveTakenEvent) and terms.counts(event.bucket):
            account = account.taken(event.bucket, event.event_date.year, event.quantity)
    if not ctx.closes_employment:
        flex = _flexibility_payout(ctx, account, terms, month)
        account = account if flex is None else flex.account
        deadline = _deadline_payout(ctx, account, terms)
        account = account if deadline is None else deadline.account
        bank = _bank_payout(ctx, account, terms)
        return RunLeave(bank.account if bank else account, deadline, flex, bank)
    account = rounded_ferie(account, rules)
    settlement = settle_leave(account, _settlement_terms(ctx, terms))
    return RunLeave(settlement.account, settlement)


#: The employer's choice for the permits of a year left untaken is unknown.
PERMIT_CARRYOVER_UNKNOWN = CalculationIssue(
    code="permit_carryover_unknown",
    message=(
        "the CCNL pays the permits not taken within their year at its end or "
        "at the deadline of the next year, at the employer's choice: state "
        "EmployerProfile.permit_carryover; nothing is paid"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="permit_carryover",
    capability=PERMIT_DEADLINE,
)


def _deadline_payout(
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms
) -> LeaveSettlement | None:
    """Pay the permits of a year left at the deadline the employer chose.

    The residual of a year is paid with the December pay when the employer
    pays at the end of the year, with the pay of the month of the deadline
    of the next year when it carries them; the balances taken first are the
    oldest, so what is left of the year is what lapses.

    Returns:
        The settlement of the lapsing balances on the regular run of the
        deadline, a provisional decision paying nothing when the employer's
        choice is unknown, ``None`` on any other run.
    """
    rules = terms.rules
    deadline = None if rules is None else rules.permit_deadline
    if deadline is None or ctx.run_kind is not RunKind.REGULAR:
        return None
    period = ctx.request.period_id
    carry = carries_permits(deadline, ctx.request.employer)
    if carry is None:
        if period.month not in {12, deadline.carry_until_month}:
            return None
        return LeaveSettlement(
            account=account,
            decision=CalculationDecision(
                capability=PERMIT_DEADLINE,
                status=CalculationStatus.PROVISIONAL,
                reason_code=PERMIT_CARRYOVER_UNKNOWN.code,
                rule=f"{terms.ruleset}:work_rules.leave_rules.permit_deadline",
                rule_version=terms.version,
                source=None
                if deadline.provenance is None
                else deadline.provenance.location,
            ),
            issues=(PERMIT_CARRYOVER_UNKNOWN,),
        )
    year = lapsing_year(deadline, period, ctx.request.employer)
    if year is None:
        return None
    lapsing = tuple(
        b
        for b in account.unsettled()
        if b.bucket in deadline.buckets and b.year == year
    )
    base = replace(_settlement_terms(ctx, terms), deadline=deadline)
    settlement = settle_leave(LeaveAccount(lapsing, account.known), base)
    return replace(
        settlement, account=account.with_balances(*settlement.account.balances)
    )


def _flexibility_payout(
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms, month: int | None
) -> LeaveSettlement | None:
    """Pay the flexibility permits due on a regular run, if the CCNL sets them.

    Returns:
        The payment, ``None`` without flexibility or on another run.
    """
    flex = None if terms.rules is None else terms.rules.flexibility
    if flex is None or ctx.run_kind is not RunKind.REGULAR:
        return None
    period = (ctx.request.period_id.year, ctx.request.period_id.month)
    return flexibility_payout(
        account, flex, _settlement_terms(ctx, terms), month, period
    )


def _bank_payout(
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms
) -> LeaveSettlement | None:
    if ctx.run_kind is not RunKind.REGULAR:
        return None
    return bank_payout(account, _settlement_terms(ctx, terms), ctx.request.period_id)
