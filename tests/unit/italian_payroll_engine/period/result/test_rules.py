"""Read employer cost from a small ledger, independent of employee tax."""

from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.result.rules import employer_cost
from tests.unit.italian_payroll_engine.reconciliation.builders import ledger_entry


@pytest.mark.parametrize(
    "tfr_account",
    [
        AccountKind.TFR_ACCRUAL,
        AccountKind.PENSION_FUND_TFR,
        AccountKind.TFR_TREASURY_FUND,
    ],
)
def test_occupational_tfr_replaces_rather_than_adds_a_quota(
    tfr_account: AccountKind,
) -> None:
    """The paid wage, benefits and employer shares count; ordinary TFR counts once."""
    entries = tuple(
        ledger_entry(str(index), account, Decimal(amount))
        for index, (account, amount) in enumerate((
            (AccountKind.CASH_EARNINGS, 1200),
            (AccountKind.EMPLOYEE_DEDUCTIONS, 200),
            (AccountKind.NON_CASH_BENEFITS, 42),
            (AccountKind.EMPLOYER_CONTRIBUTIONS, 205),
            (AccountKind.BILATERAL_FUND_EMPLOYER, 11),
            (AccountKind.PENSION_FUND_EMPLOYER, 17),
            (AccountKind.EMPLOYEE_CONTRIBUTIONS, 90),
            (AccountKind.ORDINARY_TAX, 65),
            (tfr_account, 70),
        ))
    )
    # Employer contributions already include any occupational TFR charge;
    # the ordinary quota must not be added again when that charge replaces it.
    before_tfr = 1200 - 200 + 42 + 205 + 11 + 17
    assert employer_cost(entries, occupational_tfr=False) == before_tfr + 70
    assert employer_cost(entries, occupational_tfr=True) == before_tfr
