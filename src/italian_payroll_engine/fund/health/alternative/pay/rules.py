"""The element of a fund the employer omits, as pay of the level.

A clause that puts the elemento distinto in the retribuzione di fatto
(Commercio arts. 24 and 106 to 108: "rientra nella retribuzione di fatto, di
cui all'art. 212") makes it pay like any other: the quotas of an hour and of
a day, the ratei, the leave left, the notice and the sickness hold it.  It
joins the allowances of the level instead of being posted apart, as an
element of the worker (:attr:`Allowance.individual`): the maggiorazioni on
the normale retribuzione leave it out.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.fund.health.alternative.rules import (
    a_choice,
    element_holder,
    one_per_group,
)
from italian_payroll_engine.fund.health.coverage.rules import covers_worker
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["element_code", "element_pay", "with_fund_elements"]

_ZERO = Decimal(0)
_MONTHS = 12


def element_code(fund: ContractualFund) -> str:
    """Return the allowance code of the element of ``fund``.

    Returns:
        The code of the fund and ``_element``.
    """
    return f"{fund.code}_element"


def element_pay(fund: ContractualFund, chain: MonthlyPayChain) -> Decimal:
    """Return the element of ``fund`` in the pay of a month.

    Returns:
        The amount in ``chain``; zero when the employer pays the fund.
    """
    code = element_code(fund)
    return sum((v for a, v in chain.allowances if a.code == code), _ZERO)


def with_fund_elements(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    day: date,
    category: WorkerCategory | None,
) -> CCNL:
    """Return the CCNL paying the elements of the funds the employer omits.

    Returns:
        ``ccnl`` itself when the employer states no funds (a missing fact of
        the run) or omits none whose element is pay; else a copy.  The ways of
        a group owe one element, and none when the employer pays one of them.
        A fund whose element another one holds owes that of the other, once.
    """
    stated = request.employer.contractual_funds
    if stated is None:
        return ccnl
    covered = tuple(
        fund
        for fund in ccnl.parameters.health_funds
        if covers_worker(fund, request, category, request.level_code, day)
    )
    omitted = _owed(one_per_group(covered, stated), stated)
    if not omitted:
        return ccnl
    levels = tuple(
        level.model_copy(
            update={
                "fixed_allowances": (
                    *level.fixed_allowances,
                    *(_line(level, fund, day) for fund in omitted),
                )
            }
        )
        for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels})


def _owed(
    funds: tuple[ContractualFund, ...], stated: frozenset[str]
) -> tuple[ContractualFund, ...]:
    """Return the funds of ``funds`` whose element is owed in the pay.

    Returns:
        The unpaid funds, or the paid one holding their element.
    """
    paid = stated | frozenset(f.code for f in funds if not a_choice(f))
    held = (element_holder(f, funds, paid) for f in funds if f.code not in paid)
    return tuple(f for f in held if f is not None and f.alternative_in_pay)


def _line(level: Level, fund: ContractualFund, day: date) -> Allowance:
    """Return the full-time element of ``fund`` at ``level``.

    Returns:
        The fixed amount and the rate of the minimo with the
        ``rate_allowances``, reduced with the part time and the percentage of
        an apprentice as the minimo is, or whole for both when the clause
        does not scale it (``alternative_scaled``).  A payment beyond the
        monthly ones is in the 13th (thirteen of fourteen: artisan firms of
        the Logistica).
    """
    amount = present(fund.alternative)
    fixed = _ZERO if amount.monthly is None else amount.monthly.value_at(day)
    rate = _ZERO if amount.rate is None else amount.rate.value_at(day)
    named = (
        a.monthly for a in level.fixed_allowances if a.code in fund.rate_allowances
    )
    periods = (series.period_at(day) for series in (level.base_salary, *named))
    base = sum((p.value for p in periods if p and p.value is not None), _ZERO)
    value = money(fixed + rate * base)
    payments = _MONTHS + fund.alternative_extra_payments
    return Allowance(
        code=element_code(fund),
        description=f"elemento distinto in place of {fund.description}",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=value),
            )
        ),
        months_per_year=None if fund.alternative_extra_months else payments,
        tfr_relevant=fund.alternative_tfr,
        part_time_proportionable=fund.alternative_scaled,
        apprenticeship_pct_relevant=fund.alternative_scaled,
        individual=True,
    )
