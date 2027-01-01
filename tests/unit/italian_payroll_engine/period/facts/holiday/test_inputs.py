"""Caller-stated paid holiday counts."""

import pytest

from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays


@pytest.mark.parametrize("value", [0, 1])
def test_nonnegative_holiday_count_is_accepted(value: int) -> None:
    """Zero holidays is valid as well as a positive count."""
    assert PaidHolidayDays(value).value == value
