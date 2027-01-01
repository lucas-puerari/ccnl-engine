"""The TFR a run leaves with the employer and the notice it settled."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.closing.rules import held_tfr, settled
from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.run.models import PayrollRunId, RunKind

_PERIOD = CompetencePeriod(year=2026, month=6)
_PAYMENT = date(2026, 6, 30)
_RUN = PayrollRunId(2026, 6, RunKind.REGULAR)


def _entry(
    account: AccountKind,
    amount: str,
    pay_item_kind: str = "base_salary_earning",
) -> LedgerEntry:
    """Return a ledger entry of June 2026 on ``account``.

    Returns:
        The entry, with ``pay_item_kind`` as its pay item kind.
    """
    return LedgerEntry(
        entry_id=f"e-{account}-{amount}",
        competence_period=_PERIOD,
        payment_date=_PAYMENT,
        pay_item_id="p1",
        pay_item_kind=pay_item_kind,
        account=account,
        amount=Decimal(amount),
    )


def test_held_tfr_adds_the_company_accrual_and_the_treasury_fund() -> None:
    """Company accrual 100.00 plus Fondo Tesoreria 40.00 is 140.00 held.

    The TFR paid to a pension fund (25.00) is not held with the employer.
    """
    entries = (
        _entry(AccountKind.TFR_ACCRUAL, "100.00"),
        _entry(AccountKind.TFR_TREASURY_FUND, "40.00"),
        _entry(AccountKind.PENSION_FUND_TFR, "25.00"),
    )

    assert held_tfr(entries) == Decimal("140.00")


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        ("notice_indemnity_item", "200.00"),
        ("fixed_term_indemnity_item", "500.00"),
        ("ownership_change_indemnity_item", "200.00"),
        ("resignation_indemnity_item", "300.00"),
    ],
)
def test_an_indemnity_settles_only_the_notice(kind: str, amount: str) -> None:
    """An indemnity posting marks the notice paid, not the TFR settled.

    So does the indemnity of a fixed-term contract ended early, or of a
    resignation.
    """
    entries = (_entry(AccountKind.CASH_EARNINGS, amount, pay_item_kind=kind),)

    state = settled(TerminationState(), _RUN, entries)

    assert state.notice_paid_by == _RUN
    assert state.tfr_settled_by is None


def test_a_tfr_payment_settles_only_the_tfr() -> None:
    """A TFR payment marks the settling run but does not pay the notice."""
    entries = (
        _entry(
            AccountKind.CASH_EARNINGS, "500.00", pay_item_kind="tfr_settlement_item"
        ),
    )

    state = settled(TerminationState(), _RUN, entries)

    assert state.tfr_settled_by == _RUN
    assert state.notice_paid_by is None
