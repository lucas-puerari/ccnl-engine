"""Caller-stated paid holiday counts."""

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays


@pytest.mark.parametrize("value", [0, 1])
def test_nonnegative_holiday_count_is_accepted(value: int) -> None:
    """Zero holidays is valid as well as a positive count."""
    assert PaidHolidayDays(value).value == value


@pytest.mark.parametrize("value", [-1, True, "1"])
def test_invalid_holiday_count_identifies_field_and_feature(value: object) -> None:
    """Invalid counts identify the input field and its owning feature."""
    with pytest.raises(InvalidInputError) as raised:
        PaidHolidayDays(value)  # type: ignore[arg-type]
    assert raised.value.field == "PaidHolidayDays.value"
    assert raised.value.feature == "period_facts"
