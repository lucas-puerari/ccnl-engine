"""Validation of training hours events."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.training.inputs import TrainingHoursEvent


@pytest.mark.parametrize(
    ("day", "hours", "field"),
    [
        ("2026-03-10", Decimal(1), "TrainingHoursEvent.event_date"),
        (date(2026, 3, 10), Decimal(0), "TrainingHoursEvent.hours"),
    ],
)
def test_invalid_event_identifies_the_feature(
    day: object, hours: Decimal, field: str
) -> None:
    """Both invalid fields identify the paid training feature."""
    with pytest.raises(InvalidInputError) as caught:
        TrainingHoursEvent(day, hours)  # type: ignore[arg-type]
    assert caught.value.field == field
    assert caught.value.feature == "paid_training"
