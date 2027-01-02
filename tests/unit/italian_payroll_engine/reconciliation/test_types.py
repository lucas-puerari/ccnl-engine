"""Tests for reconciliation totals."""

from decimal import Decimal

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.types import _sum_account
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


def test_empty_account_total_is_decimal_zero() -> None:
    """An absent account has a monetary zero, not an integer."""
    total = _sum_account(ResultBuilder().build(), next(iter(AccountKind)))

    assert total == Decimal(0)
    assert isinstance(total, Decimal)
