"""Tests for the information carried by validity gaps."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    SeriesGapError,
    TimeSeries,
    ValidityPeriod,
)


def test_bounded_gap_error_identifies_queried_day() -> None:
    """The error reports the day queried inside a bounded gap."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2024, 1, 1),
                valid_until=date(2025, 1, 1),
                gap_kind=SalaryGapKind.MISSING,
            ),
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=None, value=Decimal(100)
            ),
        )
    )
    with pytest.raises(SeriesGapError) as raised:
        series.value_at(date(2024, 6, 1))
    assert raised.value.day == date(2024, 6, 1)
    assert raised.value.gap_kind == SalaryGapKind.MISSING
    assert raised.value.resumes_on == date(2025, 1, 1)


def test_gap_error_preserves_kind() -> None:
    """A constructed gap error retains the supplied gap kind."""
    error = SeriesGapError(date(2024, 6, 1), SalaryGapKind.UNKNOWN, None)
    assert error.gap_kind == SalaryGapKind.UNKNOWN


def test_missing_rule_preserves_gap_kind() -> None:
    """The public missing-rule error reports the gap kind as a string."""
    error = SeriesGapError(date(2024, 6, 1), SalaryGapKind.UNKNOWN, None)
    result = error.missing_rule(ruleset=None, feature=None)
    assert result.gap_kind == "unknown"


def test_gap_exception_string_explains_gap() -> None:
    """The ValueError string explains why the date has no value."""
    error = SeriesGapError(date(2024, 6, 1), SalaryGapKind.UNKNOWN, None)
    assert str(error) == "the bundle declares a unknown gap until further notice"
