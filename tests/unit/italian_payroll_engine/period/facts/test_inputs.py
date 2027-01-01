"""Validate period hours and rotating weekly rest inputs."""

from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts, _hours


@pytest.mark.parametrize(
    ("name", "value", "field", "words"),
    [
        ("hours", "bad", "hours", "hours must be a Decimal of at least 0; got 'bad'"),
        (
            "weekly_rest_days",
            42,
            "PeriodFacts.weekly_rest_days",
            "PeriodFacts.weekly_rest_days must be a collection of dates; got 42",
        ),
        ("weekly_rest_days", ["bad"], "PeriodFacts.weekly_rest_days", "must be a date"),
        (
            "earlier_ordinary_hours",
            (Decimal(0), 4.5),
            "PeriodFacts.earlier_ordinary_hours[1]",
            "must be a Decimal of at least 0; got 4.5",
        ),
        (
            "earlier_ordinary_hours",
            (Decimal("-0.01"),),
            "PeriodFacts.earlier_ordinary_hours[0]",
            "must be a finite Decimal >= 0",
        ),
    ],
)
def test_invalid_facts_report_the_offending_field_and_value(
    name: str, value: object, field: str, words: str
) -> None:
    """Report the offending element's index for the historical hours."""
    if name == "hours":
        with pytest.raises(InvalidInputError) as caught:
            _hours(value, name)
    else:
        with pytest.raises(InvalidInputError) as caught:
            PeriodFacts(**{name: value})  # type: ignore[arg-type]
    assert caught.value.field == field
    assert caught.value.feature == "period_facts"
    if name == "hours" or value == 42:
        assert str(caught.value) == words
    else:
        assert words in str(caught.value)


def test_weekly_rest_days_normalizes_dates() -> None:
    """A supplied collection becomes an immutable set of dates."""
    day = date(2026, 1, 4)
    facts = PeriodFacts(weekly_rest_days=cast("frozenset[date]", [day, day]))
    assert facts.weekly_rest_days == frozenset({day})
    assert isinstance(facts.weekly_rest_days, frozenset)


def test_previous_hours_preserve_month_order_and_accept_zero() -> None:
    """A month without work can still occur between months with fractional hours."""
    hours = [Decimal("152.5"), Decimal(0), Decimal("120.75")]
    facts = PeriodFacts(earlier_ordinary_hours=cast("tuple[Decimal, ...]", hours))
    assert facts.earlier_ordinary_hours == (
        Decimal("152.5"),
        Decimal(0),
        Decimal("120.75"),
    )
