"""Tests for extra-month entitlement input validation."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.entitlement.models import ExtraMonthEntitlement


def test_bool_is_rejected_with_field() -> None:
    """A boolean is not a month count despite being an int subclass."""
    with pytest.raises(InvalidInputError) as raised:
        ExtraMonthEntitlement.of(True)
    assert raised.value.field == "additional_months"


def test_bool_rejection_identifies_feature() -> None:
    """The invalid input is attributed to the calendar feature."""
    with pytest.raises(InvalidInputError) as raised:
        ExtraMonthEntitlement.of(True)
    assert raised.value.feature == "calendar"


def test_bool_rejection_describes_expected_type_and_value() -> None:
    """The diagnostic describes both the expected types and rejected value."""
    with pytest.raises(InvalidInputError) as raised:
        ExtraMonthEntitlement.of(True)
    assert str(raised.value) == (
        "additional_months must be an int or a Decimal; got True"
    )
