"""Tests for availability event validation."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)


@pytest.mark.parametrize(
    ("event_date", "share", "field"),
    [
        (None, Decimal("0.5"), "IntermittentAvailabilityEvent.event_date"),
        (date(2024, 1, 1), Decimal(0), "IntermittentAvailabilityEvent.month_share"),
    ],
)
def test_invalid_event_identifies_standby_feature(
    event_date: date | None, share: Decimal, field: str
) -> None:
    """Both event fields report the feature responsible for invalid input."""
    with pytest.raises(InvalidInputError) as exc:
        IntermittentAvailabilityEvent(event_date, share)  # type: ignore[arg-type]
    assert exc.value.feature == "standby"
    assert field in str(exc.value)
