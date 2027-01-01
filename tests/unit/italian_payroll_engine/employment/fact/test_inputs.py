"""Structured errors for invalid employment fact inputs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, localcontext

import pytest

from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
    WorkPattern,
    _day_hours,
    _weekday_hours,
    check_pattern_hours,
    check_within_full_time,
)
from italian_payroll_engine.errors import InvalidInputError


def test_fractional_hour_precision_error_identifies_field_and_feature() -> None:
    """A weekly value finer than a hundredth identifies its source."""
    with pytest.raises(InvalidInputError) as caught:
        WeeklyHours(Decimal("1.001"))
    assert str(caught.value) == (
        "WeeklyHours.value must have at most two decimal places; got 1.001"
    )
    assert caught.value.field == "WeeklyHours.value"
    assert caught.value.feature == "employment_facts"


def test_fractional_hour_rejected_with_low_precision_context() -> None:
    """Rounding down prevents a carry from hiding the validation error."""
    with localcontext() as context:
        context.prec = 3
        with pytest.raises(InvalidInputError) as caught:
            WeeklyHours(Decimal("9.999"))
    assert caught.value.field == "WeeklyHours.value"


def test_day_at_24_hours_is_valid() -> None:
    """The maximum daily duration is inclusive."""
    assert _day_hours(Decimal(24), "day") == Decimal(24)


def test_reversed_idle_days_range_is_empty() -> None:
    """A reversed interval contains no days, even in an idle month."""
    pattern = WorkPattern(months=frozenset({1}))
    assert pattern.idle_days(date(2024, 2, 2), date(2024, 2, 1)) == frozenset()


@pytest.mark.parametrize(
    ("make_value", "field"),
    [
        (lambda: WeeklyHours(Decimal(-1)), "WeeklyHours.value"),
        (lambda: _weekday_hours(123), "WorkPattern.weekday_hours"),
        (lambda: WorkPattern(months=frozenset({13})), "WorkPattern.months[13]"),
        (lambda: WorkPattern(months=123), "WorkPattern.months"),  # type: ignore[arg-type]
    ],
)
def test_invalid_values_identify_feature(make_value: object, field: str) -> None:
    """Validation errors retain the employment facts feature."""
    with pytest.raises(InvalidInputError) as caught:
        make_value()  # type: ignore[operator]
    assert caught.value.field == field
    assert caught.value.feature == "employment_facts"


def test_day_above_24_hours_error_identifies_field_and_feature() -> None:
    """A day cannot contain more than 24 hours."""
    with pytest.raises(InvalidInputError) as caught:
        _day_hours(Decimal(25), "day")
    assert str(caught.value) == "day must not exceed 24 hours; got 25"
    assert caught.value.field == "day"
    assert caught.value.feature == "employment_facts"


def test_missing_weekdays_error_identifies_field_and_feature() -> None:
    """A weekly pattern must contain seven days with positive total hours."""
    with pytest.raises(InvalidInputError) as caught:
        _weekday_hours((Decimal(1),))
    assert str(caught.value) == (
        "WorkPattern.weekday_hours must list the hours of the 7 days of the "
        "week, Monday first, at least one positive; got (Decimal('1'),)"
    )
    assert caught.value.field == "WorkPattern.weekday_hours"
    assert caught.value.feature == "employment_facts"


def test_empty_pattern_error_identifies_field_and_feature() -> None:
    """A pattern must specify weekdays, months, or both."""
    with pytest.raises(InvalidInputError) as caught:
        WorkPattern()
    assert str(caught.value) == "a WorkPattern states weekday_hours, months or both"
    assert caught.value.field == "WorkPattern"
    assert caught.value.feature == "employment_facts"


def test_empty_months_error_identifies_field_and_feature() -> None:
    """A stated set of working months must not be empty."""
    with pytest.raises(InvalidInputError) as caught:
        WorkPattern(months=frozenset())
    assert str(caught.value) == "WorkPattern.months must name at least one month"
    assert caught.value.field == "WorkPattern.months"
    assert caught.value.feature == "employment_facts"


def test_mismatched_pattern_hours_error_identifies_feature() -> None:
    """Stated weekly hours must equal the sum of the pattern's days."""
    pattern = WorkPattern(weekday_hours=(Decimal(1),) * 7)
    with pytest.raises(InvalidInputError) as caught:
        check_pattern_hours(WeeklyHours(Decimal(8)), pattern)
    assert str(caught.value) == (
        "WorkPattern.weekday_hours sum to 7 hours a week; "
        "weekly_hours must state the same hours, got 8"
    )
    assert caught.value.field is None
    assert caught.value.feature == "employment_facts"


def test_hours_above_full_time_error_identifies_feature() -> None:
    """Contracted hours cannot exceed the full-time hours."""
    with pytest.raises(InvalidInputError) as caught:
        check_within_full_time(WeeklyHours(Decimal(41)), WeeklyHours(Decimal(40)))
    assert str(caught.value) == (
        "weekly_hours (41) must not exceed full_time_weekly_hours (40)"
    )
    assert caught.value.field is None
    assert caught.value.feature == "employment_facts"
