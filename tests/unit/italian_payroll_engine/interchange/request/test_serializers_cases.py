"""Request deserialization reports rejected values and envelopes."""

import json
from dataclasses import fields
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


def test_an_old_schema_error_names_the_versions_and_the_remedy() -> None:
    """An old schema reports the request feature and how to replay it."""
    with pytest.raises(InvalidInputError) as caught:
        read_request('{"schema_version": 1}', PeriodInput)
    assert caught.value.feature == "request_json"
    assert caught.value.remediation is not None
    assert "release that wrote it" in caught.value.remediation
    assert (
        str(caught.value)
        == "the request: schema_version 1 is not the 2 this engine reads"
    )


def test_wrong_kind_error_names_the_subject_and_the_expected_kind() -> None:
    """A different request kind is rejected as a request JSON error."""
    with pytest.raises(InvalidInputError) as caught:
        read_request(
            '{"schema_version": 2, "request": {"$type": "TaxYearPlan"}}', PeriodInput
        )
    assert caught.value.feature == "request_json"
    assert str(caught.value) == "cannot read the request: not a PeriodInput"


def test_invalid_json_reports_the_request_feature() -> None:
    """An unreadable envelope identifies the request JSON feature."""
    with pytest.raises(InvalidInputError) as caught:
        read_request("not JSON", PeriodInput)
    assert caught.value.feature == "request_json"


def test_invalid_tree_reports_the_request_feature() -> None:
    """A malformed tagged tree identifies the request JSON feature."""
    text = '{"schema_version": 2, "request": {"$type": "PeriodInput", "fields": []}}'
    _, errors = read_request(text, PeriodInput)
    assert len(errors) == 1
    assert errors[0].feature == "request_json"


def test_unregistered_request_subclass_cannot_be_serialized() -> None:
    """A request type outside the closed registry cannot be read back."""

    class CustomPeriodInput(PeriodInput):
        """A valid period input with an unregistered concrete type."""

    request = _period_input(Permanent(), ())
    custom = CustomPeriodInput(**{
        f.name: getattr(request, f.name) for f in fields(request) if f.init
    })
    with pytest.raises(TypeError, match="not a registered type"):
        request_to_json(custom)
