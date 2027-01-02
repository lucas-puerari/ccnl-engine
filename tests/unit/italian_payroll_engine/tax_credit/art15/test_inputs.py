"""Validation of employer-paid art. 15 expenses."""

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind


def test_zero_expense_is_accepted() -> None:
    """The documented lower bound is inclusive."""
    expense = Art15Expense(Art15Kind.HEALTH, Decimal(0))
    assert expense.amount == Decimal(0)


@pytest.mark.parametrize(
    ("kind", "amount", "field"),
    [
        (Art15Kind.HEALTH, Decimal(-1), "Art15Expense.amount"),
        ("unknown", Decimal(0), "Art15Expense.kind"),
    ],
)
def test_invalid_expense_identifies_field_and_feature(
    kind: str, amount: Decimal, field: str
) -> None:
    """Invalid values identify the field and the deduction feature."""
    with pytest.raises(InvalidInputError) as error:
        Art15Expense(cast("Art15Kind", kind), amount)
    assert error.value.field == field
    assert error.value.feature == "art15_deductions"
