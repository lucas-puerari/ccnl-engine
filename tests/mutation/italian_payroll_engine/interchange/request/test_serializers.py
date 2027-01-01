"""Request deserialization reports rejected values and envelopes."""

import json
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.interchange.request.serializers import (
    read_request,
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.variable_pay.inputs import FringeEvent
from tests.unit.italian_payroll_engine.interchange.request.test_serializers import (
    _period_input,
)


def test_first_invalid_value_is_raised_even_when_two_are_rejected() -> None:
    """The convenience reader raises the first rejected value, not the second."""
    events = (
        FringeEvent(date(2026, 3, 10), Decimal(1)),
        FringeEvent(date(2026, 3, 11), Decimal(1)),
    )
    payload = json.loads(request_to_json(_period_input(Permanent(), events)))
    encoded_events = payload["request"]["fields"]["facts"]["fields"]["events"]["$tuple"]
    for event in encoded_events:
        event["fields"]["amount"] = {"$decimal": "-1"}
    with pytest.raises(InvalidInputError) as caught:
        request_from_json(json.dumps(payload), PeriodInput)
    assert caught.value.field == "PeriodInput.facts.events[0].amount"


def test_old_schema_error_identifies_feature_and_remediation() -> None:
    """An old schema reports the request feature and how to replay it."""
    with pytest.raises(InvalidInputError) as caught:
        read_request('{"schema_version": 1}', PeriodInput)
    assert caught.value.feature == "request_json"
    assert caught.value.remediation is not None
    assert "release that wrote it" in caught.value.remediation


def test_old_schema_error_names_versions() -> None:
    """An old schema message identifies both the stored and current version."""
    with pytest.raises(InvalidInputError) as caught:
        read_request('{"schema_version": 1}', PeriodInput)
    assert (
        str(caught.value)
        == "the request: schema_version 1 is not the 2 this engine reads"
    )


def test_wrong_kind_error_identifies_feature() -> None:
    """A different request kind is rejected as a request JSON error."""
    with pytest.raises(InvalidInputError) as caught:
        read_request(
            '{"schema_version": 2, "request": {"$type": "TaxYearPlan"}}', PeriodInput
        )
    assert caught.value.feature == "request_json"


def test_wrong_kind_error_names_subject_and_expected_kind() -> None:
    """The rejected envelope names the request and its expected type."""
    with pytest.raises(InvalidInputError) as caught:
        read_request(
            '{"schema_version": 2, "request": {"$type": "TaxYearPlan"}}', PeriodInput
        )
    assert str(caught.value) == "cannot read the request: not a PeriodInput"
