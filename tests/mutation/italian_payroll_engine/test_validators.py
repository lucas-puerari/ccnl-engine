"""Regression tests for scalar input validation."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal


def test_oversized_decimal_error_identifies_field() -> None:
    """The magnitude rejection retains the input field path."""
    with pytest.raises(InvalidInputError) as raised:
        require_decimal(Decimal("1E+9"), "Input.amount", feature="payroll")
    assert raised.value.field == "Input.amount"


def test_oversized_decimal_error_identifies_feature() -> None:
    """The magnitude rejection retains the input feature."""
    with pytest.raises(InvalidInputError) as raised:
        require_decimal(Decimal("1E+9"), "Input.amount", feature="payroll")
    assert raised.value.feature == "payroll"


def test_oversized_decimal_error_describes_bound_and_value() -> None:
    """The diagnostic states the exclusive magnitude bound and rejected value."""
    with pytest.raises(InvalidInputError) as raised:
        require_decimal(Decimal("1E+9"), "Input.amount", feature="payroll")
    assert str(raised.value) == (
        "Input.amount must be a finite Decimal below 1E+9 in magnitude; "
        "got Decimal('1E+9')"
    )
