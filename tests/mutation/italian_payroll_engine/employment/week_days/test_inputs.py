"""Validation error context for full-time working days."""

from __future__ import annotations

import pytest

from italian_payroll_engine.employment.week_days.inputs import check_week_days
from italian_payroll_engine.errors import InvalidInputError


def test_invalid_week_days_error_identifies_field() -> None:
    """An unsupported schedule identifies the field the caller must correct."""
    with pytest.raises(InvalidInputError) as caught:
        check_week_days(3)
    assert caught.value.field == "Employment.full_time_week_days"


def test_invalid_week_days_error_identifies_feature() -> None:
    """An unsupported schedule identifies the employment facts feature."""
    with pytest.raises(InvalidInputError) as caught:
        check_week_days(3)
    assert caught.value.feature == "employment_facts"


def test_invalid_week_days_error_explains_supported_values() -> None:
    """The error reports the allowed schedules and the rejected input."""
    with pytest.raises(InvalidInputError) as caught:
        check_week_days(3)
    assert str(caught.value) == (
        "Employment.full_time_week_days must be 4, 5 or 6 working days, or None; got 3"
    )
