"""Validation of competence-year dates and default facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.year.competence.inputs import _a_date
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)


def test_non_date_rejection_identifies_field_and_feature() -> None:
    """A number is not a payment date and retains its validation context."""
    with pytest.raises(InvalidInputError) as error:
        _a_date(123, "payment_dates[1]")
    assert error.value.field == "payment_dates[1]"
    assert error.value.feature == "competence_year_plan"


def test_non_date_rejection_describes_expected_and_received_values() -> None:
    """The date validator explains the required type and the rejected value."""
    with pytest.raises(InvalidInputError) as error:
        _a_date(123, "payment_dates[1]")
    assert str(error.value) == (
        "payment_dates[1] must be a date (not a datetime); got 123"
    )


def test_events_in_default_facts_identify_field_and_feature() -> None:
    """Events cannot apply to all runs through the default facts."""
    event = AbsenceEvent(date(2026, 2, 9), Decimal(8), hourly_rate=Decimal(10))
    facts = replace(RESIDENT_ALGHERO, events=(event,))
    with pytest.raises(InvalidInputError) as error:
        year(commercio_l4(), facts=facts)
    assert error.value.field == "CompetenceYearPlan.default_facts"
    assert error.value.feature == "competence_year_plan"


def test_events_in_default_facts_explain_where_to_put_them() -> None:
    """The rejection explains why events belong in individual periods."""
    event = AbsenceEvent(date(2026, 2, 9), Decimal(8), hourly_rate=Decimal(10))
    facts = replace(RESIDENT_ALGHERO, events=(event,))
    with pytest.raises(InvalidInputError) as error:
        year(commercio_l4(), facts=facts)
    assert str(error.value) == (
        "default_facts must carry no event: it applies to every run "
        "without an entry in periods; put events in periods"
    )
