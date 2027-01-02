"""Validation of contract renewal arrears inputs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_date", "not a date"),
        ("amount", Decimal(-1)),
        ("separate_tax_rate", Decimal("-0.01")),
        ("unused_deductions", Decimal("-0.01")),
        ("reference_period", "2025-01"),
        ("on_termination", 1),
        ("in_tfr_base", 1),
        ("recover_overpayment", 1),
    ],
)
def test_invalid_fields_identify_the_arrears_input(field: str, value: object) -> None:
    """Invalid values are rejected with their field and feature."""
    event = ArrearsEvent(date(2026, 1, 1), Decimal(1))
    with pytest.raises(InvalidInputError) as exc:
        replace(event, **{field: value})  # type: ignore[arg-type]
    assert exc.value.field == f"ArrearsEvent.{field}"
    assert exc.value.feature == "arrears"
