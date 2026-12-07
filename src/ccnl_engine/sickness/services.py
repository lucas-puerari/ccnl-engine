"""The rules and facts a run pays a sickness episode with.

Only the run that posts the monthly pay of its month pays sick days: a
regular run, or a termination run when the regular run of its month is not
closed (:mod:`~ccnl_engine.compensation.proration.services`).  An
adjustment or extra-month run posts no monthly pay, so an episode passed
to it is rejected and no day is counted twice.

The sick days are deducted and paid with the daily quota of the CCNL
absence rule, the one a partial month is prorated with, on the pay chain of
a fully employed month.  INPS cover follows the INPS rules of the bundle
for the CCNL's tax sector, the worker's category and the contract type.
"""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.compensation.proration.rules import month_working_days
from ccnl_engine.contribution.rate.rules import resolve_rates
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.errors import DataIntegrityError
from ccnl_engine.run.models import RunKind
from ccnl_engine.sickness.cumulation.worker import SicknessWorker, disabled_of
from ccnl_engine.sickness.day.models import SickPayRules
from ccnl_engine.sickness.holiday.rules import covered_holidays
from ccnl_engine.sickness.models import SicknessHistory
from ccnl_engine.sickness.short.rules import applied_rules
from ccnl_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.capability.rule.services import Rule
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.sickness.base.models import RegimeDailyBase
    from ccnl_engine.sickness.indemnity.models import InpsSickPayRates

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


def _method(ccnl: CCNL) -> DailyDivisorMethod | None:
    """Return the daily-quota method of a sick day.

    Returns:
        The method of the sickness rules when they set their own, else the
        one of the CCNL absence rule, ``None`` without either.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    sickness, absence = work.sickness_rules, work.absence_rules
    if sickness is not None and sickness.daily_divisor_method is not None:
        return sickness.daily_divisor_method
    return None if absence is None else absence.daily_divisor_method


def _quota(ccnl: CCNL, day: date) -> DailyQuota | None:
    """Return the daily quota of a sick day in force on ``day``.

    Returns:
        The quota, ``None`` without a method, or for ``by_hourly`` without
        the hourly divisor or the daily hours.
    """
    method = _method(ccnl)
    if method is None:
        return None
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return DailyQuota(method, month_working_days(day))
    fixed = _FIXED_DIVISORS.get(method)
    if fixed is not None:
        return DailyQuota(method, fixed)
    rules = None if ccnl.work_rules is None else ccnl.work_rules.absence_rules
    hours = None if rules is None else rules.daily_hours
    period = ccnl.parameters.hourly_divisor.period_at(day)
    divisor = None if period is None else period.value
    if divisor is None or hours is None:
        return None
    return DailyQuota(method, divisor, hours)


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


def _worker(ctx: RunContext) -> SicknessWorker:
    """Return the facts of the worker a cumulated treatment is counted with.

    Returns:
        The seniority, the employment, the known sickness history, the
        probation, the week and the holidays.
    """
    request = ctx.request
    period = request.employment_period
    return SicknessWorker(
        seniority=request.seniority,
        hired_on=None if period is None else period.started_on,
        known_from=ctx.opening.accrual.sickness_known_from,
        fixed_term=request.contract_type.type == "fixed_term",
        probation_until=None if period is None else period.probation_until,
        apprentice=request.contract_type.type == "apprentice",
        programme_months=getattr(request.contract_type, "programme_months", None),
        week_days=request.full_time_week_days,
        holidays=ctx.repo.load_national_holidays(),
        disabled=disabled_of(request.roles),
    )


def sickness_terms(ctx: RunContext) -> SicknessTerms:
    """Return the rules and facts the run pays sickness episodes with.

    Returns:
        The terms of the run; without a CCNL sickness rule their rules are
        ``None`` and an episode posts nothing.
    """
    ccnl = ctx.contract.ccnl
    competence = ctx.contract.tctx.competence
    ccnl_rules = None if ccnl.work_rules is None else ccnl.work_rules.sickness_rules
    ccnl_rules, unstated = applied_rules(ccnl_rules, ctx)
    rules = None
    cover_fact = None
    if ccnl_rules is not None:
        inps = _inps_rates(ctx, ccnl_rules.inps_regime)
        category = ctx.worker_category
        cover = inps.covers(
            str(ccnl.meta.tax_sector),
            None if category is None else str(category),
            ctx.request.contract_type.type,
            ccnl.meta.ccnl_id,
        )
        rules = SickPayRules(
            inps=inps,
            inps_cover=cover,
            ccnl=ccnl_rules,
            worker=_worker(ctx),
            fixed_term=ctx.request.contract_type.type == "fixed_term",
            holidays=covered_holidays(
                ccnl_rules,
                ctx.repo.load_national_holidays(),
                competence.year,
                ctx.request.employer,
            ),
        )
        cover_fact = _CATEGORY if cover is None and category is None else None
    provenance = None if ccnl_rules is None else ccnl_rules.provenance
    regime = None if ccnl_rules is None else ccnl_rules.inps_regime
    return SicknessTerms(
        employed=_employed(ctx),
        history=SicknessHistory(ctx.opening.accrual.sickness_episodes),
        rules=rules,
        quota=_quota(ccnl, competence),
        chain=ctx.regular_chain,
        rule=f"{_name(ccnl)}:work_rules.sickness_rules",
        rule_version=(
            str(competence.year) if ccnl.ruleset is None else ccnl.ruleset.version
        ),
        source=None if provenance is None else provenance.location,
        cover_fact=cover_fact,
        fixed_term=ctx.request.contract_type.type == "fixed_term",
        apprentice=isinstance(ctx.request.contract_type, Apprentice),
        employee_rate=_employee_rate(ctx),
        paid_by_the_hour=ctx.proration.hourly is not None,
        hourly_chain=ctx.full_time_chain,
        weekly_hours=(
            None if ctx.request.weekly_hours is None else ctx.request.weekly_hours.value
        ),
        category=ctx.worker_category,
        monthly_payments=ccnl.parameters.additional_months,
        daily_base=_daily_base(ctx, regime),
        holidays=ctx.repo.load_national_holidays(),
        short_unstated=unstated,
    )


def _daily_base(ctx: RunContext, regime: str | None) -> RegimeDailyBase | None:
    """Return the daily base of the INPS regime the CCNL names.

    Returns:
        The base of the regime, ``None`` for the general one.
    """
    rates = ctx.repo.load_sick_pay_rates()
    found = next((r for r in rates.regimes if r.id == regime), None)
    return None if found is None else found.daily_base


def _inps_rates(ctx: RunContext, regime: str | None) -> InpsSickPayRates:
    """Return the INPS indemnity table of the regime the CCNL names.

    Returns:
        The bundled table, with the bands of ``regime`` when one is named.

    Raises:
        DataIntegrityError: When the bundled table has no such regime.
    """
    try:
        return ctx.repo.load_sick_pay_rates().for_regime(regime)
    except KeyError:
        msg = (
            f"{_name(ctx.contract.ccnl)}: work_rules.sickness_rules.inps_regime "
            f"{regime!r} is not a regime of the INPS sick-pay rates"
        )
        raise DataIntegrityError(msg) from None


def _employee_rate(ctx: RunContext) -> Decimal:
    """Return the INPS rate of the worker of the run, zero without one.

    Returns:
        The employee rate of the contract and category; zero for domestic
        work, which has no ordinary INPS rates.
    """
    rules = ctx.contract.year_rules
    if rules.inps is None:
        return Decimal(0)
    return resolve_rates(
        rules, ctx.request.contract_type, ctx.worker_category
    ).employee_rate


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
        _inps_rule(ctx, None if sickness is None else sickness.inps_regime),
        *_fixed_term_rule(ctx),
    )


def _fixed_term_rule(ctx: RunContext) -> tuple[Rule, ...]:
    """Return the D.L. 463/1983 art. 5 rule of a fixed-term contract.

    Returns:
        ``inps/sick-pay-rates:fixed_term`` for a fixed-term contract, else
        nothing.
    """
    if ctx.request.contract_type.type != "fixed_term":
        return ()
    limit = _inps_rates(ctx, None).fixed_term
    return (
        (
            "inps/sick-pay-rates:fixed_term",
            None if limit is None else limit.provenance,
        ),
    )


def _inps_rule(ctx: RunContext, regime: str | None) -> Rule:
    """Return the INPS indemnity bands a sick day reads, with their provenance.

    Returns:
        ``inps/sick-pay-rates:bands``, or ``:regimes[<id>]`` for a regime.
    """
    name = "bands" if regime is None else f"regimes[{regime}]"
    return (
        f"inps/sick-pay-rates:{name}",
        _inps_rates(ctx, regime).bands_provenance,
    )
