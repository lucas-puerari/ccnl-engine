"""Ordinary contribution of the solidarity fund of the CCNL on one run.

The decree of each bilateral fund of D.Lgs. 148/2015 art. 26 charges its
ordinary contribution on the INPS taxable pay of "tutti i lavoratori
dipendenti con contratto a tempo indeterminato, compresi i dirigenti"
(INPS circ. 90/2015 for the credito fund).  An apprenticeship is a
permanent contract (D.Lgs. 81/2015 art. 41 c. 1), so apprentices owe it;
a fixed-term worker does not.  The worker's share is a social contribution
withheld from the pay, like the INPS employee rate.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.results import ContributionComponent
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.employment.inputs import Apprentice, Permanent
    from italian_payroll_engine.fund.solidarity.models import SolidarityFund

__all__ = [
    "EMPLOYEE_COMPONENT",
    "EMPLOYER_COMPONENT",
    "FIXED_COMPONENT",
    "owed_rates",
    "with_solidarity_fund",
]

#: Component of the worker's share of the fund contribution.
EMPLOYEE_COMPONENT = "solidarity_fund_employee"
#: Component of the employer's share of the fund contribution.
EMPLOYER_COMPONENT = "solidarity_fund_employer"
#: Component of the fixed employer amount of the fund for each worker.
FIXED_COMPONENT = "solidarity_fund_fixed"
_BASES = ("non_ivs_employer", "ivs_employer")


def _base(breakdown: ContributionBreakdown) -> Decimal:
    """Return the INPS taxable base of the run, uncapped by the massimale.

    Returns:
        The base of the non-IVS employer component, else of the IVS one,
        else zero.
    """
    bases = {c.name: c.base for c in breakdown.components}
    return next((bases[name] for name in _BASES if name in bases), _ZERO)


def _with_fixed(
    breakdown: ContributionBreakdown, fixed: Decimal
) -> ContributionBreakdown:
    """Return ``breakdown`` with the fixed employer amount of the fund.

    Returns:
        ``breakdown`` unchanged without one; else with the component (its
        base the amount, at rate one) added to the employer total.
    """
    if not fixed:
        return breakdown
    component = ContributionComponent(FIXED_COMPONENT, fixed, Decimal(1), fixed)
    return replace(
        breakdown,
        employer=breakdown.employer + fixed,
        components=(*breakdown.components, component),
    )


def owed_rates(
    fund: SolidarityFund | None,
    contract: Permanent | FixedTerm | Apprentice,
    category: WorkerCategory | None,
) -> tuple[Decimal, Decimal] | None:
    """Return the employee and employer rates a worker owes on top of INPS.

    Returns:
        ``None`` without a fund on top of the sector rates, or for a fixed
        term or an executive the fund does not cover.
    """
    if fund is None or fund.employee_rate is None or fund.employer_rate is None:
        return None
    if isinstance(contract, FixedTerm) and not fund.covers_fixed_term:
        return None
    if category == WorkerCategory.DIRIGENTE and not fund.covers_executives:
        return None
    return fund.employee_rate, fund.employer_rate


def with_solidarity_fund(
    inp: _AmountsInput, breakdown: ContributionBreakdown
) -> tuple[ContributionBreakdown, Decimal]:
    """Return ``breakdown`` with the fund contribution of a permanent worker.

    The fixed employer amount of a fund for each worker
    (``_AmountsInput.solidarity_fixed``) is added whatever the shape of the
    fund.

    Returns:
        The breakdown with the employee and employer components added to
        their totals, and the employee rate; ``breakdown`` and zero when
        the CCNL has no fund on top of the sector rates or the contract is a
        fixed term (a fund in place of the FIS sits in the sector rates,
        :func:`~italian_payroll_engine.fund.solidarity.models.with_solidarity_tiers`).
    """
    breakdown = _with_fixed(breakdown, inp.solidarity_fixed)
    rates = owed_rates(
        inp.solidarity_fund, inp.contract_type, getattr(inp, "category", None)
    )
    if rates is None:
        return breakdown, _ZERO
    base = _base(breakdown)
    employee_rate, employer_rate = rates
    employee = money(base * employee_rate)
    employer = money(base * employer_rate)
    components = (
        ContributionComponent(EMPLOYEE_COMPONENT, base, employee_rate, employee),
        ContributionComponent(EMPLOYER_COMPONENT, base, employer_rate, employer),
    )
    added = replace(
        breakdown,
        employee=breakdown.employee + employee,
        employer=breakdown.employer + employer,
        components=(*breakdown.components, *components),
    )
    return added, employee_rate
