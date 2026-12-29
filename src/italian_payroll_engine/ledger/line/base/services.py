"""Base lines of a run: the posting intents of its salary, contributions and taxes.

Each :class:`_BaseLine` is projected both to a pay item and to a ledger
entry by :mod:`~italian_payroll_engine.ledger.services`; the tax and
credit lines come from
:mod:`~italian_payroll_engine.ledger.line.tax.services`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.line.services import WITHHOLDING, _BaseLine
from italian_payroll_engine.ledger.line.tax.services import tax_lines
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    BaseSalaryEarning,
    EmployeeWithholdingItem,
    EmployerContributionItem,
    SeniorityEarning,
    TfrAccrualItem,
)
from italian_payroll_engine.pay_item.services import _ZERO

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = ["_BaseLine", "_base_lines"]


def _earning_lines(chain: MonthlyPayChain) -> list[_BaseLine]:
    """Return the base salary, seniority and allowance lines of ``chain``.

    An allowance provided in kind is not paid: it has no line.

    Returns:
        The base salary line, then seniority and each cash allowance when
        positive.
    """
    cash = AccountKind.CASH_EARNINGS
    lines = [
        _BaseLine(
            "base_salary",
            "base_salary_earning",
            cash,
            chain.base,
            BaseSalaryEarning,
            entry_stem="cash_earnings",
        )
    ]
    if chain.seniority > _ZERO:
        lines.append(
            _BaseLine(
                "seniority",
                "seniority_earning",
                cash,
                chain.seniority,
                SeniorityEarning,
            )
        )
    lines.extend(
        _BaseLine(
            f"allowance_{allowance.code}",
            "fixed_allowance_earning",
            cash,
            amount,
            None,
            allowance_code=allowance.code,
        )
        for allowance, amount in chain.allowances
        if amount > _ZERO and not allowance.in_kind
    )
    return lines


def _pension_lines(amounts: _PeriodAmounts) -> list[_BaseLine]:
    """Return the pension fund lines of a run whose worker is enrolled.

    The employee contribution is withheld from the pay, the employer
    contribution goes to the fund and its INPS solidarity contribution to
    the employer contributions.

    Returns:
        The three lines, none when the worker is not enrolled.
    """
    pension = amounts.pension
    if pension is None:
        return []
    return [
        _BaseLine(
            "pension_fund_employee",
            WITHHOLDING,
            AccountKind.PENSION_FUND_EMPLOYEE,
            pension.employee,
            EmployeeWithholdingItem,
        ),
        _BaseLine(
            "pension_fund_employer",
            "employer_contribution_item",
            AccountKind.PENSION_FUND_EMPLOYER,
            pension.employer,
            EmployerContributionItem,
        ),
        _BaseLine(
            "pension_solidarity",
            "employer_contribution_item",
            AccountKind.EMPLOYER_CONTRIBUTIONS,
            pension.solidarity,
            EmployerContributionItem,
        ),
    ]


def _assistance_lines(amounts: _PeriodAmounts) -> list[_BaseLine]:
    """Return the shares of the contractual assistance contribution.

    The worker share is withheld from the pay; both go to the joint fund
    the CCNL collects them for.

    Returns:
        The worker and employer lines, none when the CCNL charges none.
    """
    assistance = amounts.assistance
    if assistance is None:
        return []
    return [
        _BaseLine(
            "assistance_employee",
            WITHHOLDING,
            AccountKind.BILATERAL_FUND_EMPLOYEE,
            assistance.employee,
            EmployeeWithholdingItem,
        ),
        _BaseLine(
            "assistance_employer",
            "employer_contribution_item",
            AccountKind.BILATERAL_FUND_EMPLOYER,
            assistance.employer,
            EmployerContributionItem,
        ),
    ]


def _contribution_lines(amounts: _PeriodAmounts) -> list[_BaseLine]:
    """Return the INPS employee, INPS employer and TFR lines of a run.

    Returns:
        The three lines, posted even when zero, then the pension fund and
        assistance contribution lines.
    """
    return [
        _BaseLine(
            "inps_employee",
            WITHHOLDING,
            AccountKind.EMPLOYEE_CONTRIBUTIONS,
            amounts.inps_employee,
            EmployeeWithholdingItem,
        ),
        _BaseLine(
            "inps_employer",
            "employer_contribution_item",
            AccountKind.EMPLOYER_CONTRIBUTIONS,
            amounts.inps_employer,
            EmployerContributionItem,
        ),
        _BaseLine(
            "tfr",
            "tfr_accrual_item",
            amounts.tfr.account,
            amounts.tfr.account_amount,
            TfrAccrualItem,
        ),
        *_kept_tfr(amounts),
        *_pension_lines(amounts),
        *_assistance_lines(amounts),
    ]


def _kept_tfr(amounts: _PeriodAmounts) -> list[_BaseLine]:
    """Return the TFR a partial conferment keeps out of the pension fund.

    Returns:
        One line to the company accrual or the Fondo Tesoreria when the
        worker pays part of the TFR to the fund; none otherwise.
    """
    tfr = amounts.tfr
    if not tfr.to_pension_fund or not tfr.kept_amount:
        return []
    return [
        _BaseLine(
            "tfr_kept",
            "tfr_accrual_item",
            tfr.kept_account,
            tfr.kept_amount,
            TfrAccrualItem,
        )
    ]


def _base_lines(amounts: _PeriodAmounts, chain: MonthlyPayChain) -> list[_BaseLine]:
    """Return every base line of a run, in payslip order.

    Returns:
        Earnings, contributions and TFR, IRPEF and credits, then other taxes.
    """
    return [
        *_earning_lines(chain),
        *_contribution_lines(amounts),
        *tax_lines(amounts),
    ]
