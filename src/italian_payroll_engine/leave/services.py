"""Leave of one run: accrual of its month, leave taken, residual paid.

From the leave account of the opening state to the closing one, in this order:

1. a regular run credits its competence month, when the CCNL states an accrual;
2. each leave-taken event of the run consumes its bucket, and the days that
   matured at other hours pay their difference
   (:mod:`~italian_payroll_engine.leave.hours`);
3. the permits and the banked overtime left at their deadline are paid;
4. a closing run pays the residual.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.intermittent.rules import (
    intermittent_clause,
    yearly_payments,
)
from italian_payroll_engine.compensation.service_percentage.policies import (
    service_percentage,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.full_time.rules import (
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.accrual.services import accrual_facts
from italian_payroll_engine.leave.accrual.sickness.months.rules import sick_month_notice
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import (
    accrue_banked,
    bank_payout,
)
from italian_payroll_engine.leave.deadline.rules import (
    PERMIT_CARRYOVER_UNKNOWN,
    carries_permits,
    deadline_of,
    lapsing_year,
)
from italian_payroll_engine.leave.flexibility.rules import with_grade_week
from italian_payroll_engine.leave.flexibility.services import (
    accrue_weeks,
    flexibility_payout,
)
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.hours.unstated.rules import hours_notice
from italian_payroll_engine.leave.qualification.rules import (
    operaio_service_notice,
    rotation_notice,
)
from italian_payroll_engine.leave.reduction.services import accrue_reduction
from italian_payroll_engine.leave.run.models import RunLeave
from italian_payroll_engine.leave.settlement.models import (
    PERMIT_DEADLINE,
    LeaveSettlement,
)
from italian_payroll_engine.leave.settlement.rounding.rules import rounded_ferie
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.leave.settlement.valuation.services import (
    _settlement_terms,
    bank_hour,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.leave.usage.services import _taken
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands

if TYPE_CHECKING:
    from collections.abc import Callable
    from decimal import Decimal

    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["leave_terms", "run_leave"]


def leave_rules(ctx: RunContext) -> LeaveRules | None:
    """Return the leave rules of the CCNL for the roles of the run.

    Returns:
        The rules, ``None`` when the CCNL file has none.
    """
    work = ctx.contract.ccnl.work_rules
    if work is None or work.leave_rules is None:
        return None
    rules = work.leave_rules.for_roles(ctx.request.roles)
    flex = rules.flexibility
    if flex is None or flex.schedule is None:
        return rules
    return with_grade_week(
        rules, work, ctx.contract.level.code, ctx.contract.tctx.competence
    )


def leave_terms(ctx: RunContext) -> LeaveTerms:
    """Return the leave rules of the run with the ruleset they come from.

    Returns:
        The terms the leave handler and the settlement read.
    """
    bands = CCNLOvertimeBands.of(ctx.contract.ccnl, ctx.contract.tctx.competence.year)
    ccnl, request = ctx.contract.ccnl, ctx.request
    part = part_time_ratio(request)
    spec = service_percentage(ccnl, request.roles, request.level_code)
    apart = frozenset() if spec is None else frozenset({LeaveBucket.GIORNATE_PERMESSO})
    paid = intermittent_clause(ccnl, request.roles) is not None
    vertical = is_vertical(request.work_pattern, request.full_time_week_days)
    return LeaveTerms(
        leave_rules(ctx), bands.ruleset, bands.version, part, apart, paid, vertical
    )


def run_leave(
    ctx: RunContext, bank_pay_change: Decimal, year_end_change: Callable[[int], Decimal]
) -> RunLeave:
    """Accrue the month, take the leave of the run and pay the residual.

    ``bank_pay_change`` is added to the monthly pay the banked hours are paid at.

    Returns:
        The leave account after the run, with the indemnity of a run that
        closes the employment.
    """
    account = ctx.opening.accrual.leave
    terms = leave_terms(ctx)
    rules = terms.rules
    notices: tuple[CalculationIssue, ...] = ()
    if ctx.run_kind is RunKind.REGULAR and rules is not None and rules.buckets:
        facts = accrual_facts(ctx, rules)
        account = accrue_month(account, rules, facts)
        notices = operaio_service_notice(rules, facts) + rotation_notice(rules, facts)
        if (
            rules.ferie_accrual is not None
            and rules.ferie_accrual.sickness_after_six_months is not None
        ):
            notices += sick_month_notice(ctx)
        bands = CCNLOvertimeBands.of(
            ctx.contract.ccnl,
            ctx.cp.year,
            level_code=ctx.request.level_code,
            roles=ctx.request.roles,
        )
        account = accrue_banked(account, rules, ctx.request.events, bands)
        if rules.banked_reduction is not None:
            account, election = accrue_reduction(account, rules.banked_reduction, ctx)
            notices += election
    month = ctx.request.employer.flexibility_programme_month
    if rules is not None and rules.flexibility is not None:
        account = accrue_weeks(account, rules.flexibility, ctx.request.events, month)
    run = _paid(ctx, account, terms, bank_pay_change, year_end_change)
    notices += hours_notice(
        ctx.request, account, run.account, period_hours=terms.period_hours is not None
    )
    return replace(run, issues=notices)


def _paid(
    ctx: RunContext,
    account: LeaveAccount,
    terms: LeaveTerms,
    bank_pay_change: Decimal,
    year_end_change: Callable[[int], Decimal],
) -> RunLeave:
    """Take the leave of the run and pay what lapses or is left.

    Returns:
        The account after the run with its payments.
    """
    account, hours = _taken(ctx, account, terms)
    if not ctx.closes_employment:
        month = ctx.request.employer.flexibility_programme_month
        flex = _flexibility_payout(ctx, account, terms, month)
        account = account if flex is None else flex.account
        deadline = _deadline_payout(ctx, account, terms, year_end_change)
        account = account if deadline is None else deadline.account
        bank = _bank_payout(ctx, account, terms, bank_pay_change)
        account = bank.account if bank else account
        if bank is None:
            bank = _role_bank_cashout(ctx, account, terms)
            account = bank.account if bank else account
        return RunLeave(account, deadline, flex, bank, hours)
    pay = _settlement_terms(ctx, terms, account)
    settlement = settle_leave(rounded_ferie(account, terms.rules), pay)
    return RunLeave(settlement.account, settlement, hours=hours)


def _role_bank_cashout(
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms
) -> LeaveSettlement | None:
    """Settle banked hours of a role allowed immediate cashout.

    Returns:
        The settlement when the role has unspent hours, otherwise ``None``.
    """
    clause = None if terms.rules is None else terms.rules.banked_overtime
    if clause is None or not clause.cashout_role:
        return None
    if clause.cashout_role not in (ctx.request.roles or ()):
        return None
    due = tuple(
        b
        for b in account.unsettled()
        if b.bucket is clause.bucket and b.residual_twelfths > 0
    )
    if not due:
        return None
    payable = LeaveAccount(due, account.known)
    paid = settle_leave(payable, _settlement_terms(ctx, terms, payable))
    return replace(paid, account=account.with_balances(*paid.account.balances))


def _deadline_payout(
    ctx: RunContext,
    account: LeaveAccount,
    terms: LeaveTerms,
    year_end_change: Callable[[int], Decimal],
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
    period = ctx.request.period_id
    deadline = deadline_of(terms.rules, period.month)
    if deadline is None or ctx.run_kind is not RunKind.REGULAR:
        return None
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
    lapsed = LeaveAccount(lapsing, account.known)
    base = replace(_settlement_terms(ctx, terms, lapsed), deadline=deadline)
    if lapsing and deadline.year_end_pay and year < period.year:
        base = replace(
            base,
            monthly_pay=money(base.monthly_pay + year_end_change(year)),
        )
    if deadline.extra_months:
        payments = yearly_payments(ctx.contract.ccnl, ctx.contract.tctx.competence)
        base = replace(
            base,
            monthly_pay=money(base.monthly_pay * payments / 12),
            outside_tfr=money(base.outside_tfr * payments / 12),
        )
    settlement = settle_leave(lapsed, base)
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
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms, change: Decimal
) -> LeaveSettlement | None:
    if ctx.run_kind is not RunKind.REGULAR:
        return None
    now = _settlement_terms(ctx, terms)
    then = replace(
        now,
        monthly_pay=money(now.monthly_pay + change),
        hour_bases=bank_hour(ctx, account, terms.rules),
    )
    employer = ctx.request.employer
    return bank_payout(
        account,
        then,
        ctx.request.period_id,
        employer.bank_service_lapsed_hours,
        employer.bank_overtime_hourly_amount,
    )
