"""Validate period hours and rotating weekly rest inputs."""

from datetime import date
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts, _hours


def test_hours_rejects_non_decimal_with_details() -> None:
    """Invalid hours identify the value, field, expected type and feature."""
    with pytest.raises(InvalidInputError) as caught:
        _hours("bad", "hours")
    assert caught.value.field == "hours"
    assert caught.value.feature == "period_facts"
    assert str(caught.value) == "hours must be a Decimal of at least 0; got 'bad'"


def test_weekly_rest_days_normalizes_dates() -> None:
    """A supplied collection becomes an immutable set of dates."""
    day = date(2026, 1, 4)
    facts = PeriodFacts(weekly_rest_days=cast("frozenset[date]", [day, day]))
    assert facts.weekly_rest_days == frozenset({day})
    assert isinstance(facts.weekly_rest_days, frozenset)


def test_weekly_rest_days_rejects_non_collection() -> None:
    """A non-collection is rejected with its validation details."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(weekly_rest_days=cast("frozenset[date]", 42))
    assert caught.value.field == "PeriodFacts.weekly_rest_days"
    assert caught.value.feature == "period_facts"
    assert str(caught.value) == (
        "PeriodFacts.weekly_rest_days must be a collection of dates; got 42"
    )


def test_weekly_rest_days_rejects_non_date() -> None:
    """Each rest day must be a date, with the field and feature reported."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(weekly_rest_days=cast("frozenset[date]", ["bad"]))
    assert caught.value.field == "PeriodFacts.weekly_rest_days"
    assert caught.value.feature == "period_facts"
