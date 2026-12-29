"""Contractual contribution a CCNL owes a fund for every worker.

The amount is fixed per level and month
(:class:`~italian_payroll_engine.fund.models.ContractualFundContribution`): a run that
posts
the pay of its month owes it, an extra-month run only when the clause says so, in
proportion to its ratei, and so do the ratei of the extra months a termination
settles with the last month.  The clause may set the categories it covers, a
minimum of days worked in the month, a proportion for part time and a minimum
length of a fixed term (CNCE vademecum on the Prevedi contribution).  A level
or a category the clause gives no amount for owes an amount the engine does
not compute: the run has an incomplete issue.  A partial month or part time
the clause gives no rule for pays the full amount and traverses
:data:`PARTIAL_VARIANT`, an open limitation the CCNL declares.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.fund.contractual.deferral.rules import (
    deferred_ratei,
    new_hire,
)
from italian_payroll_engine.fund.contractual.models import (
    CATEGORY_UNKNOWN,
    EARLIER_HOURS_UNKNOWN,
    FEATURE,
    HOURS_UNKNOWN,
    UNCOVERED,
    ContractualRun,
)
from italian_payroll_engine.fund.contractual.policies import (
    contributing,
    not_permanent,
    worked_days,
)
from italian_payroll_engine.fund.universal.rules import (
    universal_amount,
    universal_fund,
    universal_rules,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.fund.contractual.deferral.rules import NewHire
    from italian_payroll_engine.fund.models import (
        ContractualFundContribution,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "PARTIAL_VARIANT",
    "ContractualRun",
    "contractual_paths",
    "contractual_rules",
    "contractual_run",
]

_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_ONE = Decimal(1)
_EURO = Decimal(1)
_DAY = timedelta(days=1)
#: Variant of the CCNL limitation a partial month or part time traverses.
PARTIAL_VARIANT = "contractual_fund_partial"
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})

_NONE = ContractualRun()


def contractual_run(ctx: RunContext) -> ContractualRun:
    """Return the contractual contribution the run owes, and why.

    Returns:
        The amount, the clause read, the limitation paths and the issue.
    """
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    extra = ctx.run_kind in _EXTRA_KINDS
    if spec is None:
        return _universal(ctx, extra=extra)
    if not (_pays_month(ctx) or (extra and spec.extra_months)):
        return _NONE
    return _by_category(spec, ctx, extra=extra)


def _by_category(
    spec: ContractualFundContribution, ctx: RunContext, *, extra: bool
) -> ContractualRun:
    category = ctx.worker_category
    if spec.categories is not None and category is None:
        return ContractualRun(issue=CATEGORY_UNKNOWN)
    hire = new_hire(ctx)
    if not_permanent(spec, ctx) or (hire is not None and hire.waiting):
        return _NONE
    if category in (spec.hourly_categories or ()):
        return _NONE if extra else _hourly(spec, ctx, hire)
    if spec.categories and category not in spec.categories:
        return ContractualRun(issue=UNCOVERED)
    return _by_month(spec, ctx, hire, extra=extra)


def _universal(ctx: RunContext, *, extra: bool) -> ContractualRun:
    fund = universal_fund(ctx.contract.ccnl)
    if fund is None or not (_pays_month(ctx) or (extra and fund.extra_months)):
        return _NONE
    amount = universal_amount(ctx, fund)
    return _NONE if amount is None else ContractualRun(amount, fund.universal_rate)


def _by_month(
    spec: ContractualFundContribution,
    ctx: RunContext,
    hire: NewHire | None,
    *,
    extra: bool,
) -> ContractualRun:
    """Return the monthly amount of the level, or the ratei of an extra month.

    The fourth month of a new hire adds the first three, and the ratei of the
    extra months paid in them.

    Returns:
        The amount, an issue when the level has none.
    """
    key, series = _series(spec, ctx)
    if series is None:
        return ContractualRun(issue=UNCOVERED)
    added = spec.not_enrolled_monthly
    if contributing(ctx.request.pension_fund):
        added = None
    with rule_scope(ruleset=ctx.contract.ccnl.meta.ccnl_id, feature=FEATURE):
        day = ctx.contract.tctx.competence
        monthly = series.value_at(day)
        monthly += _ZERO if added is None else added.value_at(day)
    monthly = _part_time(spec, ctx, monthly)
    if extra:
        months = _ZERO if ctx.accrual is None else Decimal(ctx.accrual.months)
        amount = money(monthly * months / _TWELVE)
        return ContractualRun(amount, series, key=key, not_enrolled=added)
    read = ContractualRun(series=series, key=key, not_enrolled=added)
    run = _monthly(spec, ctx, monthly, read)
    if hire is not None and hire.catches_up:
        ratei = money(monthly * deferred_ratei(ctx) / _TWELVE)
        run = replace(run, amount=run.amount + monthly * hire.rule.months + ratei)
    if not spec.extra_months:
        return run
    # The ratei of the extra months settled at termination owe the amount
    # an extra-month run of the same ratei would.
    settled = sum(
        (money(monthly * Decimal(s.months) / _TWELVE) for s in ctx.settlements),
        _ZERO,
    )
    return replace(run, amount=run.amount + settled)


def _hourly(
    spec: ContractualFundContribution, ctx: RunContext, hire: NewHire | None
) -> ContractualRun:
    """Return the amount per ordinary hour worked of an hourly category.

    CNCE vademecum: "dovrà essere calcolato [...] con esclusivo riferimento
    [...] alle ore ordinarie effettivamente lavorate", the monthly amount
    "arrotondato all'euro".  The fourth month of a new hire adds the amount
    of each earlier one, on ``PeriodFacts.earlier_ordinary_hours``.

    Returns:
        The amount rounded to the euro, an issue without the hours or the
        level amount.
    """
    apprentice = isinstance(ctx.request.contract_type, Apprentice)
    level = ctx.contract.level.code
    key, series = f"hourly[{level}]", (spec.hourly_by_level or {}).get(level)
    if apprentice and spec.apprentice_hourly is not None:
        key, series = "hourly[apprentice]", spec.apprentice_hourly
    hours = ctx.request.ordinary_hours_worked
    if series is None:
        return ContractualRun(issue=UNCOVERED)
    if hours is None:
        return ContractualRun(series=series, issue=HOURS_UNKNOWN, key=key)
    with rule_scope(ruleset=ctx.contract.ccnl.meta.ccnl_id, feature=FEATURE):
        rate = series.value_at(ctx.contract.tctx.competence)
    paid = [hours.value]
    if hire is not None and hire.catches_up:
        earlier = ctx.request.earlier_ordinary_hours
        if earlier is None:
            return ContractualRun(series=series, issue=EARLIER_HOURS_UNKNOWN, key=key)
        paid += earlier
    amount = sum(
        ((rate * h).quantize(_EURO, rounding=ROUND_HALF_UP) for h in paid), _ZERO
    )
    return ContractualRun(amount, series, key=key)


def _pays_month(ctx: RunContext) -> bool:
    return ctx.run_kind in _PAYING_KINDS and ctx.proration.posts_pay


def _series(
    spec: ContractualFundContribution, ctx: RunContext
) -> tuple[str, TimeSeries | None]:
    apprentice = isinstance(ctx.request.contract_type, Apprentice)
    if apprentice and spec.apprentice_monthly is not None:
        return "apprentice", spec.apprentice_monthly
    level = ctx.contract.level.code
    return level, spec.monthly_by_level.get(level)


def _monthly(
    spec: ContractualFundContribution,
    ctx: RunContext,
    monthly: Decimal,
    read: ContractualRun,
) -> ContractualRun:
    request = ctx.request
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    part_time = hours is not None and full is not None and hours.value < full.value
    if spec.minimum_days_in_month is not None and (
        worked_days(ctx) < spec.minimum_days_in_month
    ):
        return read
    partial = (
        ctx.proration.partial
        and spec.minimum_days_in_month is None
        and not spec.whole_in_partial_month
    )
    unruled = partial or (part_time and spec.part_time_proportional is None)
    paths = frozenset(
        {f"{ctx.contract.ccnl.meta.ccnl_id}/{PARTIAL_VARIANT}"} if unruled else ()
    )
    return replace(read, amount=monthly, paths=paths)


def _part_time(
    spec: ContractualFundContribution, ctx: RunContext, monthly: Decimal
) -> Decimal:
    """Return the monthly amount in proportion to the weekly hours.

    Returns:
        ``monthly`` of a full time and of a clause without the proportion.
    """
    hours, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    if not spec.part_time_proportional or hours is None or full is None:
        return monthly
    return money(monthly * min(hours.value / full.value, _ONE))


def contractual_paths(ctx: RunContext) -> frozenset[str]:
    """Return the limitation paths the contractual contribution traversed.

    Returns:
        The paths of :func:`contractual_run`.
    """
    return contractual_run(ctx).paths


def contractual_rules(ctx: RunContext, prefix: str) -> tuple[Rule, ...]:
    """Return the clause of the contractual contribution the run read.

    Returns:
        The amount in force of the series the run read, empty without one.
    """
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    run = contractual_run(ctx)
    series = run.series
    if series is None:
        return ()
    if spec is None:
        return universal_rules(ctx, prefix)
    rule = f"{prefix}:contractual_fund_contribution"
    day = ctx.contract.tctx.competence
    read = ((run.key, series), ("not_enrolled", run.not_enrolled))
    return tuple(
        (f"{rule}[{key}][{p.valid_from}]", p.provenance or spec.provenance)
        for key, s in read
        if s is not None and (p := s.period_at(day)) is not None
    )
