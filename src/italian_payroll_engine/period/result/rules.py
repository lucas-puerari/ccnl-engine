"""The employer cost of a run, read from its ledger."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _sum_ledger

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry

__all__ = ["employer_cost"]

#: Accounts added to the gross, net of unpaid absences, for the employer cost.
_EMPLOYER_COST_ACCOUNTS = (
    AccountKind.NON_CASH_BENEFITS,
    AccountKind.EMPLOYER_CONTRIBUTIONS,
    AccountKind.BILATERAL_FUND_EMPLOYER,
    AccountKind.TFR_ACCRUAL,
    AccountKind.PENSION_FUND_EMPLOYER,
    AccountKind.PENSION_FUND_TFR,
    AccountKind.TFR_TREASURY_FUND,
)


def employer_cost(
    entries: tuple[LedgerEntry, ...], *, occupational_tfr: bool = False
) -> Decimal:
    """Return the cost of the run to the employer.

    Args:
        entries: Posted payroll lines.
        occupational_tfr: Whether the fund replaces the TFR cost.

    Returns:
        The cash earnings net of the employee deductions, plus the employer
        accounts of :data:`_EMPLOYER_COST_ACCOUNTS`.
    """
    cost = _sum_ledger(entries, AccountKind.CASH_EARNINGS) - _sum_ledger(
        entries, AccountKind.EMPLOYEE_DEDUCTIONS
    )
    for account in _EMPLOYER_COST_ACCOUNTS:
        if occupational_tfr and account in {
            AccountKind.TFR_ACCRUAL,
            AccountKind.PENSION_FUND_TFR,
            AccountKind.TFR_TREASURY_FUND,
        }:
            continue
        cost += _sum_ledger(entries, account)
    return cost
