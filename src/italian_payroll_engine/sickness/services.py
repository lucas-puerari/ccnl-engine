"""The rules and facts a run pays a sickness episode with.

Only the run that posts the monthly pay of its month pays sick days: a
regular run, or a termination run when the regular run of its month is not
closed (:mod:`~italian_payroll_engine.compensation.proration.services`).  An
adjustment or extra-month run posts no monthly pay, so an episode passed
to it is rejected and no day is counted twice.

The sick days are deducted and paid with the daily quota of the CCNL
sickness rule, else of its absence rule, the one a partial month is prorated
with, on the pay chain of a fully employed month.  INPS cover follows the
INPS rules of the bundle for the CCNL's tax sector, the worker's category and
the contract type.
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.part_time.services import with_equivalent_weeks
from italian_payroll_engine.absence.weekly.rules import weekly_divisor
from italian_payroll_engine.compensation.hourly.absence.rules import contract_week
from italian_payroll_engine.compensation.proration.rules import month_working_days
from italian_payroll_engine.compensation.sunday_holiday.absence.rules import (
    worked_sundays,
)
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.fund.solidarity.coverage.rules import covered_fund
from italian_payroll_engine.fund.solidarity.services import owed_rates
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.sickness.cumulation.worker.models import worker_of
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.event.rules import on_event_base
from italian_payroll_engine.sickness.fund.rules import fund_rules, no_fund_additions
from italian_payroll_engine.sickness.holiday.category.rules import category_holidays
from italian_payroll_engine.sickness.holiday.rules import covered_holidays
from italian_payroll_engine.sickness.indemnity.services import (
    daily_base,
    fixed_term_rule,
    inps_cover,
    inps_rates,
    inps_rule,
)
from italian_payroll_engine.sickness.models import SicknessHistory
from italian_payroll_engine.sickness.notice.rules import notice_due
from italian_payroll_engine.sickness.owed.rules import pay_share
from italian_payroll_engine.sickness.pay.therapy.rules import therapy_monthly_pay
from italian_payroll_engine.sickness.seasonal.rules import paid_by_inps
from italian_payroll_engine.sickness.short.rules import applied_rules
from italian_payroll_engine.sickness.term.pattern.rules import with_days_off
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.sickness.variant.rules import section_unstated
from italian_payroll_engine.sickness.wage.rules import derived_wages
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.piecework.average.services import (
    piecework_by_day,
)
from italian_payroll_engine.variable_pay.reflection.services import (
    run_pay_share,
    run_shift_average,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["sickness_rules", "sickness_terms"]

_CATEGORY = "category"
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_FIXED_DIVISORS = {
    DailyDivisorMethod.BY_22: Decimal(22),
    DailyDivisorMethod.BY_25: Decimal(25),
    DailyDivisorMethod.BY_26: Decimal(26),
    DailyDivisorMethod.BY_30: Decimal(30),
}


def _name(ccnl: CCNL) -> str:
    return f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id


def _method(ccnl: CCNL, *, partial: bool = False) -> DailyDivisorMethod | None:
    """Return the daily-quota method of a sick day.

    Args:
        ccnl: The CCNL of the worker.
        partial: Whether the run pays part of its month.

    Returns:
        The method of the sickness rules when they set their own, else the
        one of the CCNL absence rule, ``None`` without either.  A partial
        month paid by the working days of the month keeps them for its sick
        days: in other parts they could deduct more than it pays.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    sickness, absence = work.sickness_rules, work.absence_rules
    general = None if absence is None else absence.daily_divisor_method
    if partial and general is DailyDivisorMethod.BY_MONTH_HOURS:
        return general
    own = None if sickness is None else sickness.daily_divisor_method
    return general if own is None else own


def _quota(
    ccnl: CCNL,
    day: date,
    rest_day: int,
    *,
    partial: bool = False,
    level: str = "",
    weekly_hours: Decimal | None = None,
    week_days: int | None = None,
) -> DailyQuota | None:
    """Return the daily quota of a sick day in force on ``day``.

    ``rest_day`` is the weekly rest of the worker, without a quota;
    ``partial`` tells that the run pays part of its month.

    Returns:
        The quota, ``None`` without a method, or for ``by_hourly`` without
        the hourly divisor or the daily hours.
    """
    method = _method(ccnl, partial=partial)
    if method is None:
        return None
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return DailyQuota(method, month_working_days(day, rest_day), rest_day=rest_day)
    rules = present(ccnl.work_rules).absence_rules
    weekly = weekly_divisor(ccnl, rules, day, level, weekly_hours, week_days)
    if weekly is not None:
        return DailyQuota(*weekly, rest_day=rest_day, week_assumed=week_days is None)
    fixed = _FIXED_DIVISORS.get(method)
    if fixed is not None:
        return DailyQuota(method, fixed, rest_day=rest_day)
    hours = None if rules is None else rules.daily_hours
    period = ccnl.parameters.hourly_divisor.period_at(day)
    divisor = None if period is None else period.value
    if divisor is None or hours is None:
        return None
    return DailyQuota(method, divisor, hours, rest_day)


def _employed(ctx: RunContext) -> tuple[date, date] | None:
    """Return the employed days of the month whose monthly pay the run posts.

    Returns:
        The employed span of a partial month or the whole month; ``None``
        for a run that posts no monthly pay.
    """
    if ctx.run_kind not in _PAYING_KINDS or not ctx.proration.posts_pay:
        return None
    if ctx.proration.span is not None:
        return ctx.proration.span
    year, month = ctx.cp.year, ctx.cp.month
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def _holidays(ctx: RunContext, rules: SicknessRules) -> frozenset[date]:
    """Return the holidays of the run the target of ``rules`` applies on.

    Returns:
        The weekday ones and, for a worker who rests on another day, those on
        a Sunday (:func:`worked_sundays`).
    """
    weekdays = covered_holidays(
        rules,
        ctx.repo.load_national_holidays(),
        ctx.contract.tctx.competence.year,
        ctx.request.employer,
    )
    return weekdays | worked_sundays(ctx, rules.holiday)


def _headcount_rules(
    rules: SicknessRules | None, headcount: int
) -> SicknessRules | None:
    """Apply a clause that pays only INPS after the waiting days at small employers.

    Returns:
        The rules with no flat top-up below their threshold, otherwise unchanged.
    """
    threshold = None if rules is None else rules.inps_only_below_headcount
    if rules is None or threshold is None or headcount >= threshold:
        return rules
    return rules.model_copy(update={"full_pay_integration_rate": Decimal(0)})


def _reduced_exclusion(ctx: RunContext, rules: SicknessRules | None) -> Decimal:
    """Scale the exclusion from the reduced target for indefinite-term staff.

    Returns:
        The amount per month at the worker's hours, or zero without the clause.
    """
    cumulation = None if rules is None else rules.cumulation
    if cumulation is None or not isinstance(ctx.request.contract_type, Permanent):
        return Decimal(0)
    ratio = part_time_ratio(ctx.request) or Decimal(1)
    return cumulation.reduced_monthly_exclusion * ratio


def sickness_terms(ctx: RunContext) -> SicknessTerms:
    """Return the rules and facts the run pays sickness episodes with.

    Returns:
        The terms of the run; without a CCNL sickness rule their rules are
        ``None`` and an episode posts nothing.
    """
    ccnl = ctx.contract.ccnl
    competence, contract = ctx.contract.tctx.competence, ctx.request.contract_type
    ccnl_rules = None if ccnl.work_rules is None else ccnl.work_rules.sickness_rules
    ccnl_rules = _headcount_rules(ccnl_rules, ctx.request.employer.headcount.value)
    ccnl_rules = on_event_base(ccnl_rules, ctx.regular_chain)
    ccnl_rules, unstated = applied_rules(ccnl_rules, ctx)
    ccnl_rules, fund_unstated = fund_rules(
        ccnl_rules, ctx.request.employer.extra_legem_fund_member
    )
    additions = no_fund_additions(ccnl_rules, ctx)
    rules = None
    cover_fact = None
    if ccnl_rules is not None:
        inps = inps_rates(ctx, ccnl_rules.inps_regime)
        category = ctx.worker_category
        cover = inps_cover(ctx, inps, category)
        rules = SickPayRules(
            inps=inps,
            inps_cover=cover,
            ccnl=ccnl_rules,
            worker=worker_of(ctx),
            fixed_term=contract.type == "fixed_term",
            seasonal_direct=paid_by_inps(contract, ccnl_rules.seasonal_advanced),
            holidays=_holidays(ctx, ccnl_rules),
            pay_share=pay_share(ctx.regular_chain, ccnl_rules.owed),
            indemnity_additions=additions,
        )
        cover_fact = _CATEGORY if cover is None and category is None else None
    provenance = None if ccnl_rules is None else ccnl_rules.provenance
    rule_path = "work_rules.sickness_rules"
    if additions is not None:
        provenance = additions.provenance
        rule_path += ".no_fund_additions"
    regime = None if ccnl_rules is None else ccnl_rules.inps_regime
    employed = _employed(ctx)
    quota = with_days_off(
        _quota(
            ccnl,
            competence,
            ctx.request.weekly_rest_day.number,
            partial=ctx.proration.partial,
            level=ctx.request.level_code,
            weekly_hours=(
                None
                if ctx.request.full_time_weekly_hours is None
                else ctx.request.full_time_weekly_hours.value
            ),
            week_days=ctx.request.full_time_week_days,
        ),
        ctx,
    )
    return SicknessTerms(
        employed=employed,
        history=SicknessHistory(ctx.opening.accrual.sickness_episodes),
        rules=rules,
        quota=with_equivalent_weeks(quota, ctx, employed),
        chain=ctx.regular_chain,
        therapy_monthly_pay=therapy_monthly_pay(ctx, ccnl_rules),
        rule=f"{_name(ccnl)}:{rule_path}",
        rule_version=(
            str(competence.year) if ccnl.ruleset is None else ccnl.ruleset.version
        ),
        source=None if provenance is None else provenance.location,
        category_holidays=category_holidays(
            ccnl, ctx.worker_category, lambda rules: _holidays(ctx, rules)
        ),
        cover_fact=cover_fact,
        fixed_term=contract.type == "fixed_term",
        apprentice=isinstance(contract, Apprentice),
        employee_rate=_employee_rate(ctx),
        paid_by_the_hour=ctx.proration.hourly is not None,
        hourly_chain=ctx.full_time_chain,
        weekly_hours=contract_week(ctx),
        category=ctx.worker_category,
        monthly_payments=ccnl.parameters.additional_months,
        daily_base=daily_base(ctx, regime),
        holidays=ctx.repo.load_national_holidays(),
        short_unstated=unstated,
        fund_unstated=fund_unstated,
        section_unstated=section_unstated(ccnl, ctx.request.employer),
        reference_wages=derived_wages(
            ctx,
            ccnl_rules,
            fixed_term=contract.type == "fixed_term",
        ),
        agreed_share=run_pay_share(ctx) + run_shift_average(ctx),
        piecework=piecework_by_day(ctx),
        thermal_cure=None if ccnl.work_rules is None else ccnl.work_rules.thermal_cure,
        notice_sickness=None
        if ccnl.work_rules is None
        else ccnl.work_rules.notice_sickness,
        notice_due=notice_due(ctx.request.employment_period),
        reduced_monthly_exclusion=_reduced_exclusion(ctx, ccnl_rules),
        roles=ctx.request.held_roles or frozenset(),
    )


def _employee_rate(ctx: RunContext) -> Decimal:
    """Return the contribution rate of the worker of the run.

    The indemnity of the insurer bears no contribution, so its value in gross
    pay leaves out every share withheld from the pay: that of INPS and that
    of a solidarity fund on top of it (the FSBA of the artisan firms).

    Returns:
        The employee rate of the contract and category; zero for domestic
        work, which has no ordinary INPS rates.
    """
    rules = ctx.contract.year_rules
    if rules.inps is None:
        return Decimal(0)
    contract, category = ctx.request.contract_type, ctx.worker_category
    inps = resolve_rates(rules, contract, category).employee_rate
    fund = owed_rates(covered_fund(ctx), contract, category)
    return inps if fund is None else inps + fund[0]


def sickness_rules(ctx: RunContext) -> tuple[Rule, ...]:
    """Return the rules a sickness episode reads, with their provenance.

    Returns:
        The CCNL sickness and absence rules and the INPS indemnity rules.
    """
    ccnl = ctx.contract.ccnl
    name = _name(ccnl)
    work = ccnl.work_rules
    sickness = None if work is None else work.sickness_rules
    absence = None if work is None else work.absence_rules
    return (
        (
            f"{name}:work_rules.sickness_rules",
            None if sickness is None else sickness.provenance,
        ),
        (
            f"{name}:work_rules.absence_rules",
            None if absence is None else absence.provenance,
        ),
        inps_rule(ctx, None if sickness is None else sickness.inps_regime),
        *fixed_term_rule(ctx),
    )
