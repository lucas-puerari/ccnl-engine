"""Contributions of a special pension fund that the sector rates do not hold.

The IVS rates and the credit rate of the fund already sit in the INPS rates
of the run
(:func:`~italian_payroll_engine.contribution.special_fund.models.with_special_fund`).
This module adds what depends on the split of the pay between its fixed
part (the pay chain of the month) and its accessory part (the events):

- the uplift of the fixed pay, on which the fund charges its IVS: the
  base is the fixed pay raised by the uplift share, or the fixed pay plus
  the accessory pay when that is more (INPS circ. 35/2011 par. 2.1: "le
  competenze accessorie sono assoggettabili a contribuzione [...] solo per
  la eventuale parte eccedente la maggiorazione del 18%"), declared apart
  with the IVS on it alone (par. 5.3, <ImponibileFondoIntegr>); the
  allowances the fund names in ``uplift_excluded`` are not raised;
- the assistance contribution of the worker on a share of the fixed pay
  net of the worker's IVS on it (par. 3).

A net deduction of the events (an unpaid absence) lowers the fixed pay; a
net addition is accessory pay.  The tredicesima and the quattordicesima
are not monthly fixed pay: neither applies to them.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.contribution.results import ContributionComponent
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.contribution.special_fund.models import (
        SpecialPensionFund,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "ASSISTANCE_EMPLOYEE",
    "UPLIFT_EMPLOYEE",
    "UPLIFT_EMPLOYER",
    "FundContributions",
    "uplift_excluded",
    "with_fund_contributions",
]

#: Worker IVS on the uplift of the fixed pay.
UPLIFT_EMPLOYEE = "fund_uplift_ivs_employee"
#: Employer IVS on the uplift of the fixed pay.
UPLIFT_EMPLOYER = "fund_uplift_ivs_employer"
#: Worker assistance contribution of the fund.
ASSISTANCE_EMPLOYEE = "fund_assistance_employee"

_ZERO = Decimal(0)


@dataclass(frozen=True)
class FundContributions:
    """What the fund adds to the run.

    Attributes:
        breakdown: The INPS breakdown with the fund's components.
        uplift: The uplift of the fixed pay, part of the pension base.
        employee_rate: Rate of the worker's assistance contribution on the
            fixed pay, for the projection of the taxable.
    """

    breakdown: ContributionBreakdown
    uplift: Decimal
    employee_rate: Decimal


def _fixed_and_accessory(inp: _AmountsInput) -> tuple[Decimal, Decimal]:
    """Return the fixed and the accessory pay of a monthly run.

    Returns:
        Zero and zero on a tredicesima or a quattordicesima.
    """
    if inp.additional_month:
        return _ZERO, _ZERO
    events = inp.event_inps_base
    return max(inp.monthly_gross + min(events, _ZERO), _ZERO), max(events, _ZERO)


def _uplift(inp: _AmountsInput, fund: SpecialPensionFund, ivs_base: Decimal) -> Decimal:
    """Return the uplift of the fixed pay within the IVS massimale.

    Returns:
        The uplift share of the fixed pay less the accessory pay, not below
        zero and not past what the massimale leaves of the year.
    """
    if fund.fixed_pay_uplift is None:
        return _ZERO
    fixed, accessory = _fixed_and_accessory(inp)
    raised = max(fixed - inp.public.uplift_excluded, _ZERO)
    uplift = max(money(raised * fund.fixed_pay_uplift) - accessory, _ZERO)
    ceiling = None if inp.rules.inps is None else inp.rules.inps.ceiling
    if inp.ivs_ceiling_applies and ceiling is not None:
        room = max(ceiling - inp.ytd_inps_base - ivs_base, _ZERO)
        uplift = min(uplift, room)
    return uplift


def _with(
    breakdown: ContributionBreakdown,
    employee: tuple[ContributionComponent, ...],
    employer: tuple[ContributionComponent, ...],
) -> ContributionBreakdown:
    """Return ``breakdown`` with the components, employee ones first.

    Returns:
        The breakdown with the amounts added to its totals.
    """
    if not employee and not employer:
        return breakdown
    components = breakdown.components
    split = next(
        (i for i, c in enumerate(components) if c.name.endswith("_employer")),
        len(components),
    )
    return replace(
        breakdown,
        employee=breakdown.employee + sum((c.amount for c in employee), _ZERO),
        employer=breakdown.employer + sum((c.amount for c in employer), _ZERO),
        components=(*components[:split], *employee, *components[split:], *employer),
    )


def _component(name: str, base: Decimal, rate: Decimal) -> ContributionComponent:
    return ContributionComponent(name, base, rate, money(base * rate))


def with_fund_contributions(
    inp: _AmountsInput, breakdown: ContributionBreakdown, ivs_base: Decimal
) -> FundContributions:
    """Return ``breakdown`` with the uplift IVS and the assistance of the fund.

    Args:
        inp: Input of the amounts of the run.
        breakdown: INPS breakdown of the run so far.
        ivs_base: IVS base of the run, capped at the massimale.

    Returns:
        The breakdown with the components that are not zero, the uplift and
        the worker rate; ``breakdown`` unchanged without a special fund.
    """
    fund = inp.public.special_fund
    if fund is None:
        return FundContributions(breakdown, _ZERO, _ZERO)
    rates = resolve_rates(inp.rules, inp.contract_type, inp.category)
    uplift = _uplift(inp, fund, ivs_base)
    employee: list[ContributionComponent] = []
    employer: list[ContributionComponent] = []
    if uplift > _ZERO:
        employee.append(_component(UPLIFT_EMPLOYEE, uplift, rates.employee_ivs_rate))
        employer.append(_component(UPLIFT_EMPLOYER, uplift, rates.employer_ivs_rate))
    rate = _ZERO
    assistance = fund.assistance
    fixed, _ = _fixed_and_accessory(inp)
    if assistance is not None and fixed > _ZERO:
        share = (1 - rates.employee_ivs_rate) * assistance.base_share
        base = money(fixed * share)
        employee.append(_component(ASSISTANCE_EMPLOYEE, base, assistance.employee_rate))
        rate = assistance.employee_rate * share
    return FundContributions(
        _with(breakdown, tuple(employee), tuple(employer)), uplift, rate
    )


def uplift_excluded(ctx: RunContext) -> Decimal:
    """Return the pay of the run in the allowances the uplift leaves out.

    Returns:
        The sum of the pay chain's allowances whose code the special fund of
        the CCNL names in ``uplift_excluded``; zero without one.
    """
    fund = ctx.contract.ccnl.parameters.special_pension_fund
    codes = () if fund is None else fund.uplift_excluded
    return sum((v for a, v in ctx.chain.allowances if a.code in codes), _ZERO)
