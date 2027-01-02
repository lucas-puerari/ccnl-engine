"""The employer cost of a run, read from its ledger."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import CostAxis
from italian_payroll_engine.pay_item.services import _require_resolution, _sum_ledger

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver

__all__ = ["employer_cost", "recovered_advances"]

_FAMILY_ALLOWANCE = "family_allowance_earning"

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


def recovered_advances(
    entries: tuple[LedgerEntry, ...],
    resolver: PolicyResolver,
    context: PolicyContext,
    *,
    own_family_allowance: bool,
) -> Decimal:
    """Return the gross pay that an institution gives back to the employer.

    The pay-item policies mark these sums ``third_party_cash``: the INPS and
    INAIL indemnities, the assegno per il nucleo familiare and the awards of a
    bilateral fund, set off in the contribution return or refunded.

    Args:
        entries: Posted payroll lines.
        resolver: The pay-item policies.
        context: The facts a policy is read with.
        own_family_allowance: Whether the employer bears the family allowance
            itself.  D.P.R. 797/1955 art. 79 leaves the public administrations
            out of the INPS scheme that refunds it (artt. 42-43).

    Returns:
        The sum of the cash earnings paid for an institution.
    """
    return sum(
        (
            entry.amount
            for entry in entries
            if entry.account is AccountKind.CASH_EARNINGS
            and not (own_family_allowance and entry.pay_item_kind == _FAMILY_ALLOWANCE)
            and _require_resolution(resolver, entry.pay_item_kind, context).cost
            is CostAxis.THIRD_PARTY_CASH
        ),
        Decimal(0),
    )


def employer_cost(
    entries: tuple[LedgerEntry, ...],
    *,
    recovered: Decimal,
    occupational_tfr: bool = False,
) -> Decimal:
    """Return the cost of the run to the employer.

    Args:
        entries: Posted payroll lines.
        recovered: The :func:`recovered_advances` of the run.
        occupational_tfr: Whether the fund replaces the TFR cost.

    Returns:
        The cash earnings net of the employee deductions and of what an
        institution gives back, plus the employer accounts of
        :data:`_EMPLOYER_COST_ACCOUNTS`.
    """
    cost = (
        _sum_ledger(entries, AccountKind.CASH_EARNINGS)
        - _sum_ledger(entries, AccountKind.EMPLOYEE_DEDUCTIONS)
        - recovered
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
