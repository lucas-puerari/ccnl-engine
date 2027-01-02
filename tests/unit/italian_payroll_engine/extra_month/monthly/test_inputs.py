"""Validation of monthly ratei events."""

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent


def test_invalid_date_reports_field_and_feature() -> None:
    """An invalid date identifies the field and the base salary capability."""
    with pytest.raises(InvalidInputError) as error:
        MonthlyRateiEvent(event_date=None)  # type: ignore[arg-type]
    assert error.value.field == "MonthlyRateiEvent.event_date"
    assert error.value.feature == "base_salary"
