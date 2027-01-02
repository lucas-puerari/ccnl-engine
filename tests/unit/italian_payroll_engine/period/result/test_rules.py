"""Read employer cost from a small ledger, independent of employee tax."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
from italian_payroll_engine.period.result.rules import (
    employer_cost,
    recovered_advances,
)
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
    none = Decimal(0)
    assert employer_cost(entries, recovered=none) == before_tfr + 70
    assert employer_cost(entries, recovered=none, occupational_tfr=True) == before_tfr


def test_what_an_institution_gives_back_leaves_the_cost() -> None:
    """1,200 of pay, 300 of it advanced, and 205 of contributions cost 1,105."""
    entries = (
        ledger_entry("pay", AccountKind.CASH_EARNINGS, Decimal(1200)),
        ledger_entry("inps", AccountKind.EMPLOYER_CONTRIBUTIONS, Decimal(205)),
    )
    assert employer_cost(entries, recovered=Decimal(300)) == 1105


def _line(
    kind: str, amount: int, account: AccountKind = AccountKind.CASH_EARNINGS
) -> LedgerEntry:
    entry = ledger_entry(f"{kind}_{amount}", account, Decimal(amount))
    return entry.model_copy(update={"pay_item_kind": kind})


def _policy(kind: str, cost: str) -> _Rule:
    return _Rule(
        policy_id=f"test/{kind}",
        policy_version="1",
        kinds=(kind,),
        effective_from=date(2026, 1, 1),
        effective_until=None,
        tax="ordinary",
        contribution="excluded",
        tfr="excluded",
        cost=cost,
        legal_basis="Test policy",
    )


@pytest.mark.parametrize(("own", "recovered"), [(False, 367), (True, 327)])
def test_only_cash_paid_for_a_third_party_is_recovered(
    *, own: bool, recovered: int
) -> None:
    """300 and 27 of indemnity, and 40 of family allowance unless the body's own.

    The salary is the employer's, and so is a line of a third party posted
    to an account other than the cash earnings.
    """
    resolver = PolicyResolver([
        _policy("indemnity", "third_party_cash"),
        _policy("family_allowance_earning", "third_party_cash"),
        _policy("salary", "employee_cash"),
    ])
    entries = (
        _line("salary", 1200),
        _line("indemnity", 300),
        _line("indemnity", 27),
        _line("indemnity", 5, AccountKind.EMPLOYEE_DEDUCTIONS),
        _line("family_allowance_earning", 40),
    )
    context = PolicyContext(year=2026, as_of=date(2026, 3, 27))
    paid = recovered_advances(entries, resolver, context, own_family_allowance=own)
    assert paid == recovered


def test_no_line_recovers_a_decimal_zero() -> None:
    """An empty run has the money type of the other amounts."""
    context = PolicyContext(year=2026, as_of=date(2026, 3, 27))
    paid = recovered_advances(
        (), PolicyResolver([]), context, own_family_allowance=False
    )
    assert isinstance(paid, Decimal)
    assert paid == 0
