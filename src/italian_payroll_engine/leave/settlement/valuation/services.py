"""Pay and working hours used to value leave settlements."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity.rules import (
    indemnity_allowances,
    outside_tfr,
)
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    part_time_ratio,
)
from italian_payroll_engine.leave.accrual.services import vertical_week_ratio
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import (
    bank_premiums,
)
from italian_payroll_engine.leave.flexibility.services import (
    flexibility_premiums,
)
from italian_payroll_engine.leave.hours.change.rules import ferie_share
from italian_payroll_engine.leave.hours.services import (
    hours_shares,
)
from italian_payroll_engine.leave.settlement.models import (
    SettlementTerms,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.reflection.services import (
    ferie_day_extra,
    run_pay_share,
)
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    shift_average_outside_tfr,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase


def _in_basis(chain: MonthlyPayChain, rules: LeaveRules | None) -> MonthlyPayChain:
    """Return ``chain`` without the elements the indemnity leaves out.

    Returns:
        ``chain`` itself when the basis of the CCNL names none.
    """
    basis = None if rules is None else rules.termination
    if basis is None or not basis.excluded:
        return chain
    kept = ((a, v) for a, v in chain.allowances if a.code not in basis.excluded)
    return replace(chain, allowances=tuple(kept))


def _monthly_pay(
    ctx: RunContext, whole: MonthlyPayChain, rules: LeaveRules | None
) -> Decimal:
    """Return the monthly pay of ``whole`` the leave is paid at.

    Returns:
        Its base, seniority and the allowances in the basis of ``rules``, with
        the variable pay of the run.
    """
    chain = _in_basis(whole, rules)
    fixed = chain.base + chain.seniority + indemnity_allowances(chain)
    return money(fixed + run_pay_share(ctx))


def _exit_hours_shares(
    ctx: RunContext, terms: LeaveTerms, account: LeaveAccount, monthly: Decimal
) -> dict[LeaveBucket, Decimal]:
    """Keep the pay floor separately from the hours valuation of known lots.

    Returns:
        The non-default pay shares of the leave buckets.
    """
    chains = ctx.month_chains
    ratio = part_time_ratio(ctx.request) or Decimal(1)
    rules = terms.rules
    pays = [_monthly_pay(ctx, chain, rules) for _, chain in chains.stretches]
    mean = _monthly_pay(ctx, chains.month, rules)
    fallback = ferie_share(account, monthly, mean, pays)
    unknown = fallback.get(LeaveBucket.FERIE, Decimal(1))
    # Known lots already account for the hours change. Compare rates at
    # closing hours so the pay floor cannot count that change a second time.
    known = unknown
    if hours_changes(ctx.request):
        mean = _monthly_pay(ctx, chains.full_time.scaled_for_part_time(ratio), rules)
        known = ferie_share(account, monthly, mean, pays).get(
            LeaveBucket.FERIE, Decimal(1)
        )
    return fallback | hours_shares(
        account,
        ctx.cp.year,
        ratio,
        terms.period_hours,
        unknown_ferie_share=unknown,
        known_ferie_share=known,
        payment_year=ctx.contract.tctx.payment.year,
    )


def _proportional_chain(ctx: RunContext) -> MonthlyPayChain:
    """Select the pay elements that may be adjusted for accrual hours.

    Returns:
        The closing full-time chain stripped of non-proportional allowances.
    """
    chains = ctx.month_chains
    full = chains.full_stretches[-1] if chains.full_stretches else chains.full_time
    return replace(
        full,
        allowances=tuple(
            (a, v) for a, v in full.allowances if a.part_time_proportionable
        ),
    )


def _vertical_ferie_pay(ctx: RunContext, rules: LeaveRules) -> Decimal | None:
    """Return the monthly pay that values a day of leave of a vertical week.

    The days are already reduced to the days worked, so a day is worth the
    full-time day times the hours the worker does on it: three whole days of
    five give one, three half days a half, four long days of a full-time
    week one and a quarter.

    Returns:
        The full-time monthly pay times the hours of a worked day over those
        of a full-time day; ``None`` when every day of the week is worked.
    """
    week = vertical_week_ratio(ctx.request, rules)
    if week is None:
        return None
    chains = ctx.month_chains
    full = chains.full_stretches[-1] if chains.full_stretches else chains.full_time
    hours = part_time_ratio(ctx.request)
    share = (Decimal(1) if hours is None else hours) / week
    return _monthly_pay(ctx, full, rules) * share


def bank_hour(
    ctx: RunContext, account: LeaveAccount, rules: LeaveRules | None
) -> dict[LeaveBucket, HourlyBase]:
    """Return the overtime hour the unspent hours of the bank are paid at.

    Returns:
        ``{bucket: base}`` on the last day of the competence, for a bank of
        ``overtime_hour`` with hours left; empty otherwise.
    """
    bank = None if rules is None else rules.banked_overtime
    if bank is None or not bank.overtime_hour:
        return {}
    if not any(
        b.bucket is bank.bucket and b.residual_twelfths > 0 for b in account.unsettled()
    ):
        return {}
    day = ctx.contract.tctx.competence
    return {
        bank.bucket: hourly_terms(ctx).base(day, None, "overtime", overtime=True)
    }


def _settlement_terms(
    ctx: RunContext, terms: LeaveTerms, account: LeaveAccount | None = None
) -> SettlementTerms:
    """Return the pay in force, and what the days of ``account`` are worth in it.

    A month whose terms change pays at the last ones, but for the ferie of
    :func:`~italian_payroll_engine.leave.hours.change.rules.ferie_share`.

    Returns:
        The terms of an indemnity or of a payment of leave.
    """
    ccnl, competence = ctx.contract.ccnl, ctx.contract.tctx.competence
    period = ctx.request.employment_period
    divisor = ccnl.parameters.hourly_divisor.period_at(competence)
    chains = ctx.month_chains
    rules = terms.rules
    closing = _in_basis(chains.closing, rules)
    monthly = _monthly_pay(ctx, chains.closing, rules)
    kept = LeaveAccount() if account is None else account
    proportional = _in_basis(_proportional_chain(ctx), rules)
    return SettlementTerms(
        leave=terms,
        monthly_pay=monthly,
        vertical_ferie_pay=(
            _vertical_ferie_pay(ctx, rules)
            if rules is not None and rules.vertical_week_prorated
            else None
        ),
        hourly_divisor=None if divisor is None else divisor.value,
        hourly_pay_elements=ctx.request.hourly_pay_elements,
        part_time_ratio=part_time_ratio(ctx.request),
        hours_shares={}
        if account is None
        else _exit_hours_shares(ctx, terms, kept, monthly),
        competence_period=ctx.cp,
        payment_date=ctx.contract.tctx.payment,
        tag=ctx.run_id,
        resolver=ctx.resolver,
        context=ctx.policy_context,
        premiums=(
            flexibility_premiums(ccnl, terms.rules, competence)
            | bank_premiums(
                kept, None if terms.rules is None else terms.rules.banked_overtime
            )
        ),
        ferie_day_extra=ferie_day_extra(ctx),
        recover_excess=None if period is None else period.recover_excess_ferie,
        leave_cashout_eligible=None
        if period is None
        else period.leave_cashout_eligible,
        outside_tfr=outside_tfr(closing) + shift_average_outside_tfr(ccnl, ctx.request),
        full_time_hours_pay=proportional.base
        + proportional.seniority
        + indemnity_allowances(proportional),
        full_time_hours_outside_tfr=outside_tfr(proportional),
        hour_bases=bank_hour(ctx, kept, rules),
    )
