"""Validation of reinstatement backpay inputs."""

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)


def test_single_day_span_and_rate_boundaries() -> None:
    """A span can be one day and a rate can include zero or one."""
    day = date(2026, 1, 1)
    for rate in (Decimal(0), Decimal(1)):
        event = ReinstatementBackpayEvent(day, day, day, separate_tax_rate=rate)
        assert event.first_day == event.last_day == day
        assert event.separate_tax_rate == rate


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_date", None),
        ("first_day", None),
        ("last_day", None),
        ("already_paid", Decimal(-1)),
        ("unused_deductions", Decimal(-1)),
        ("separate_tax_rate", Decimal("-0.01")),
        ("separate_tax_rate", Decimal("1.01")),
    ],
)
def test_invalid_inputs_identify_the_field(field: str, value: object) -> None:
    """Dates and bounded decimals are rejected with structured field metadata."""
    values: dict[str, Any] = {
        "event_date": date(2026, 3, 1),
        "first_day": date(2026, 1, 1),
        "last_day": date(2026, 1, 31),
        field: value,
    }
    with pytest.raises(InvalidInputError) as error:
        ReinstatementBackpayEvent(**values)
    assert error.value.field == field
    assert error.value.feature == "reinstatement_backpay"


def test_reversed_span_identifies_last_day() -> None:
    """A reversed span points to the end of the span."""
    with pytest.raises(InvalidInputError) as error:
        ReinstatementBackpayEvent(date(2026, 3, 1), date(2026, 2, 1), date(2026, 1, 31))
    assert error.value.field == "last_day"
