"""Tests for availability event validation."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)


@pytest.mark.parametrize(
    ("event_date", "share"),
    [(None, Decimal("0.5")), (date(2024, 1, 1), Decimal(0))],
)
def test_invalid_event_identifies_standby_feature(
    event_date: date | None, share: Decimal
) -> None:
    """Both event fields report the feature responsible for invalid input."""
    with pytest.raises(InvalidInputError) as exc:
        IntermittentAvailabilityEvent(event_date, share)  # type: ignore[arg-type]
    assert exc.value.feature == "standby"
