"""Regression tests for scalar input validation."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal


def test_negative_decimal_at_magnitude_limit_is_rejected() -> None:
    """The exclusive magnitude limit also applies to negative values."""
    with pytest.raises(InvalidInputError):
        require_decimal(Decimal("-1E+9"), "Input.amount", feature="payroll")


def test_decimal_just_below_magnitude_limit_is_accepted() -> None:
    """Values smaller in magnitude than one billion pass the safety bound."""
    require_decimal(Decimal(999999999), "Input.amount", feature="payroll")


def test_an_oversized_decimal_is_rejected_with_its_context() -> None:
    """The bound, the value, the field, the feature and the correction."""
    with pytest.raises(InvalidInputError) as raised:
        require_decimal(Decimal("1E+9"), "Input.amount", feature="payroll")
    assert str(raised.value) == (
        "Input.amount must be a finite Decimal below 1E+9 in magnitude; "
        "got Decimal('1E+9')"
    )
    assert raised.value.feature == "payroll"
    assert raised.value.field == "Input.amount"
    assert raised.value.remediation == (
        "Supply Input.amount as a finite Decimal below 1E+9 in magnitude."
    )
