"""Reading comparison totals from pay items and ledger accounts."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.comparison.totals.models import (
    TotalDifference,
    TotalsComparison,
    read_total,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)


@pytest.fixture
def result() -> PeriodResult:
    """Build a period result for each test.

    Returns:
        The calculated period result.
    """
    return PayrollEngine.bundled().calculate_period(period(commercio_l4(), 1))


def test_tax_adds_withholdings_and_subtracts_refunds(result: PeriodResult) -> None:
    """Tax is withholding net of refunds, excluding unrelated accounts."""
    expected = Decimal(100) + Decimal(20) - Decimal(7) - Decimal(3)
    template = result.ledger_entries[0]
    entries = tuple(
        template.model_copy(update={"account": account, "amount": Decimal(amount)})
        for account, amount in (
            (AccountKind.ORDINARY_TAX, "100"),
            (AccountKind.SURTAX, "20"),
            (AccountKind.TAX_REFUNDS, "7"),
            (AccountKind.SURTAX_REFUNDS, "3"),
            (AccountKind.CASH_EARNINGS, "500"),
        )
    )
    assert read_total(replace(result, ledger_entries=entries), "tax") == expected


def test_empty_accounts_return_decimal_zero(result: PeriodResult) -> None:
    """An empty account sum is a Decimal, not an integer."""
    expected = Decimal(0)
    actual = read_total(replace(result, ledger_entries=()), "tax")
    assert actual == expected
    assert type(actual) is Decimal


def test_base_salary_sums_only_base_salary_items(result: PeriodResult) -> None:
    """Two base items add together; an allowance is not base salary."""
    expected = Decimal(100) + Decimal(25)
    base = next(i for i in result.pay_items if i.kind == "base_salary_earning")
    allowance = next(i for i in result.pay_items if i.kind == "fixed_allowance_earning")
    items = (
        base.model_copy(update={"amount": Decimal(100)}),
        base.model_copy(update={"amount": Decimal(25)}),
        allowance.model_copy(update={"amount": Decimal(500)}),
    )
    assert read_total(replace(result, pay_items=items), "base_salary") == expected


def test_empty_base_salary_returns_decimal_zero(result: PeriodResult) -> None:
    """An empty pay-item sum is a Decimal, not an integer."""
    expected = Decimal(0)
    actual = read_total(replace(result, pay_items=()), "base_salary")
    assert actual == expected
    assert type(actual) is Decimal


def _comparison(*within: bool) -> TotalsComparison:
    differences = tuple(
        TotalDifference("tax", Decimal(100), Decimal(100), Decimal(0), flag)
        for flag in within
    )
    return TotalsComparison(differences, ("base_salary",), Decimal("0.01"), False)


def test_one_total_outside_the_tolerance_is_not_a_match() -> None:
    """A total within the tolerance does not make up for one outside."""
    assert _comparison(True, False).matches is False


def test_totals_within_the_tolerance_match_whatever_else() -> None:
    """A total not compared and a result not payable do not change it."""
    assert _comparison(True, True).matches is True
