"""Sign invariants: amounts that a payslip never carries as negative.

These checks are distinct from the accounting identities of
``ledger_invariants``: an identity can hold while a component has the wrong
sign.

Implemented invariants:
    gross_non_negative: ``period_gross >= 0``.
    employee_deduction_non_negative: every EMPLOYEE_DEDUCTIONS and
        PERSONAL_WITHHOLDINGS entry is ``>= 0``; refunds and adjustments
        use an explicit account.
    substitute_tax_non_negative: every SUBSTITUTE_TAX entry is ``>= 0``;
        a refund is never a negative substitute tax.
    ordinary_tax_non_negative: every ORDINARY_TAX entry is ``>= 0``; an
        IRPEF refund uses the TAX_REFUNDS account (``tax_refund_item``).
    credit_non_negative: every CREDITS, CREDIT_RECOVERIES,
        CREDIT_RECOVERY_SHORTFALL, TAX_REFUNDS and SURTAX_REFUNDS entry is
        ``>= 0``: a
        credit taken back is a recovery, not a negative credit.
    employee_contribution_non_negative and
    employer_contribution_non_negative: every EMPLOYEE_CONTRIBUTIONS and
        EMPLOYER_CONTRIBUTIONS entry is ``>= 0``, and so is every entry of
        the three PENSION_FUND accounts and of TFR_TREASURY_FUND; a
        correction of past
        contributions is a distinct movement, not a negative contribution.
        The one exception is the conguaglio of the additional 1% IVS
        (INPS msg. 5327/2015 par. 2.3): a credit to the worker can exceed
        the contributions of the run, so an EMPLOYEE_CONTRIBUTIONS entry
        may go down to the credit of the settlement component and no lower.
    net_pay_non_negative: ``period_net >= 0``.  A run whose pay does not
        cover its deductions records the difference as payroll debt before
        reconciliation. A negative net reaching this check is an engine error.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.additional_ivs.rules import (
    SETTLEMENT_COMPONENT,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

__all__: list[str] = []

_ZERO = Decimal(0)

#: Accounts whose every entry must be non-negative, with the invariant code.
_NON_NEGATIVE_ACCOUNTS: tuple[tuple[AccountKind, InvariantCode], ...] = (
    (AccountKind.EMPLOYEE_DEDUCTIONS, InvariantCode.EMPLOYEE_DEDUCTION_NON_NEGATIVE),
    (
        AccountKind.PERSONAL_WITHHOLDINGS,
        InvariantCode.EMPLOYEE_DEDUCTION_NON_NEGATIVE,
    ),
    (AccountKind.SUBSTITUTE_TAX, InvariantCode.SUBSTITUTE_TAX_NON_NEGATIVE),
    (AccountKind.ORDINARY_TAX, InvariantCode.ORDINARY_TAX_NON_NEGATIVE),
    (
        AccountKind.EMPLOYEE_CONTRIBUTIONS,
        InvariantCode.EMPLOYEE_CONTRIBUTION_NON_NEGATIVE,
    ),
    (
        AccountKind.EMPLOYER_CONTRIBUTIONS,
        InvariantCode.EMPLOYER_CONTRIBUTION_NON_NEGATIVE,
    ),
    (
        AccountKind.PENSION_FUND_EMPLOYEE,
        InvariantCode.EMPLOYEE_CONTRIBUTION_NON_NEGATIVE,
    ),
    (
        AccountKind.PENSION_FUND_EMPLOYER,
        InvariantCode.EMPLOYER_CONTRIBUTION_NON_NEGATIVE,
    ),
    (AccountKind.PENSION_FUND_TFR, InvariantCode.EMPLOYER_CONTRIBUTION_NON_NEGATIVE),
    (AccountKind.TFR_TREASURY_FUND, InvariantCode.EMPLOYER_CONTRIBUTION_NON_NEGATIVE),
    (AccountKind.CREDITS, InvariantCode.CREDIT_NON_NEGATIVE),
    (AccountKind.CREDIT_RECOVERIES, InvariantCode.CREDIT_NON_NEGATIVE),
    (AccountKind.CREDIT_RECOVERY_SHORTFALL, InvariantCode.CREDIT_NON_NEGATIVE),
    (AccountKind.NET_PAY_SHORTFALL, InvariantCode.CREDIT_NON_NEGATIVE),
    (AccountKind.NET_PAY_DEBT_RECOVERY, InvariantCode.EMPLOYEE_DEDUCTION_NON_NEGATIVE),
    (AccountKind.TAX_REFUNDS, InvariantCode.CREDIT_NON_NEGATIVE),
    (AccountKind.SURTAX_REFUNDS, InvariantCode.CREDIT_NON_NEGATIVE),
)


def _floor(result: PeriodResult, account: AccountKind) -> Decimal:
    """Return the lowest amount an entry of ``account`` may post.

    Returns:
        The credit of the additional 1% IVS conguaglio for the employee
        contributions, when the run settles one; zero otherwise.
    """
    if account is not AccountKind.EMPLOYEE_CONTRIBUTIONS:
        return _ZERO
    settled = sum(
        (
            c.amount
            for c in result.contribution_breakdown.components
            if c.name == SETTLEMENT_COMPONENT
        ),
        _ZERO,
    )
    return min(_ZERO, settled)


def check_account_non_negative(
    result: PeriodResult,
    account: AccountKind,
    code: InvariantCode,
) -> list[ReconciliationViolation]:
    """Check that every entry of ``account`` has a non-negative amount.

    An employee contribution entry may be as low as the credit of the
    additional 1% IVS conguaglio of the run.

    Returns:
        One violation, coded ``code``, per entry posting less than allowed.
    """
    floor = _floor(result, account)
    return [
        ReconciliationViolation(
            invariant_id=code,
            message=(
                f"LedgerEntry '{e.pay_item_id}' posts a negative amount "
                f"{e.amount} to {account.value}"
            ),
            expected=floor,
            actual=e.amount,
        )
        for e in result.ledger_entries
        if e.account == account and e.amount < floor
    ]


def _check_non_negative_total(
    value: Decimal, code: InvariantCode, name: str
) -> list[ReconciliationViolation]:
    """Return a violation when the result total ``value`` is negative.

    Returns:
        A single violation coded ``code`` when ``value < 0``.
    """
    if value >= _ZERO:
        return []
    return [
        ReconciliationViolation(
            invariant_id=code,
            message=f"{name} is negative",
            expected=_ZERO,
            actual=value,
        )
    ]


def check_signs(result: PeriodResult) -> list[ReconciliationViolation]:
    """Run every sign invariant against ``result``.

    Returns:
        List of :class:`ReconciliationViolation` instances, empty when all pass.
    """
    violations = _check_non_negative_total(
        result.period_gross, InvariantCode.GROSS_NON_NEGATIVE, "period_gross"
    )
    for account, code in _NON_NEGATIVE_ACCOUNTS:
        violations.extend(check_account_non_negative(result, account, code))
    violations.extend(
        _check_non_negative_total(
            result.period_net, InvariantCode.NET_PAY_NON_NEGATIVE, "period_net"
        )
    )
    return violations
