"""Compute an occupational fund on actual pay, not the INPS minimum."""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.occupational_fund.models import (
        OccupationalFund,
    )
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


def pension_fraction(start: date, end: date, birth: date | None, age: int) -> Decimal:
    """Return the share of the paid calendar span before the birthday.

    Args:
        start: First paid date of this run.
        end: Last paid date of this run.
        birth: Worker birth date, if declared.
        age: Age when the pension contribution stops.

    Returns:
        Fraction of the inclusive span before the limiting birthday.
    """
    if birth is None:
        return Decimal(1)
    try:
        birthday = birth.replace(year=birth.year + age)
    except ValueError:
        birthday = date(birth.year + age, 2, 28)
    days = (end - start).days + 1
    return Decimal(max(0, min(days, (birthday - start).days))) / Decimal(days)


def occupational_fund(ctx: RunContext) -> OccupationalFund | None:
    """Select the agreement fund only for workers covered by its terms.

    Returns:
        The applicable fund or ``None`` for an uncovered worker.
    """
    fund = ctx.contract.ccnl.parameters.occupational_fund
    if fund is None or (fund.categories and ctx.worker_category not in fund.categories):
        return None
    if fund.required_role is not None and fund.required_role not in (
        ctx.request.roles or ()
    ):
        return None
    return fund


def occupational_terms(ctx: RunContext) -> Decimal:
    """Return the fraction of this run's paid span before the age limit.

    Args:
        ctx: Run dates, birth date, and agreement parameters.

    Returns:
        Share of the pay subject to the pension contribution.
    """
    fund = occupational_fund(ctx)
    if fund is None:
        return Decimal(1)
    year, month = ctx.cp.year, ctx.cp.month
    start, end = ctx.proration.span or (
        date(year, month, 1),
        date(year, month, calendar.monthrange(year, month)[1]),
    )
    seniority = ctx.request.seniority
    birth = None if seniority is None else seniority.birth_date
    return pension_fraction(start, end, birth, fund.pension_until_age)


def with_occupational_fund(
    inp: _AmountsInput, breakdown: ContributionBreakdown
) -> tuple[ContributionBreakdown, Decimal]:
    """Post worker and employer fund shares, including the employer surcharge.

    Args:
        inp: Run pay, occupational rates, and birthday fraction.
        breakdown: Contributions already computed by the ordinary rules.

    Returns:
        Updated breakdown and worker rate for projected taxable income.
    """
    fund = inp.occupational_fund
    if fund is None:
        return breakdown, _ZERO
    base = max(_ZERO, inp.monthly_gross + inp.event_inps_base)
    pension_base = base * inp.occupational_pension_fraction

    def component(name: str, pay: Decimal, rate: Decimal) -> ContributionComponent:
        return ContributionComponent(name, pay, rate, money(pay * rate))

    employee = (
        component("occupational_pension_employee", pension_base, fund.pension_employee),
        component("occupational_injury_employee", base, fund.injury_employee),
    )
    employer = (
        component("occupational_pension_employer", pension_base, fund.pension_employer),
        component("occupational_injury_employer", base, fund.injury_employer),
        component("occupational_tfr_employer", base, fund.tfr_employer),
    )
    total = sum((c.base * c.rate for c in (*employee, *employer)), _ZERO)
    surcharge = component("occupational_surcharge_employer", total, fund.surcharge)
    components = breakdown.components
    split = next(
        (i for i, c in enumerate(components) if c.name.endswith("_employer")),
        len(components),
    )
    return (
        replace(
            breakdown,
            employee=breakdown.employee + sum((c.amount for c in employee), _ZERO),
            employer=breakdown.employer
            + sum((c.amount for c in (*employer, surcharge)), _ZERO),
            components=(
                *components[:split],
                *employee,
                *components[split:],
                *employer,
                surcharge,
            ),
        ),
        fund.injury_employee
        + fund.pension_employee * inp.occupational_pension_fraction,
    )
