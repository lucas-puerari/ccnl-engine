"""Every error of a request in JSON, each at its path, in one pass."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Apprentice, Employment
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.interchange.request.serializers import (
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.interchange.request.validators import validate_request_json
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan


def _request() -> PeriodInput:
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal("15.00"))
    return PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Apprentice(months_elapsed=7),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(overtime, overtime)),
    )


def _payload() -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(request_to_json(_request()))
    return payload


def test_a_valid_request_has_no_error() -> None:
    """The JSON of a request built in Python validates clean."""
    assert validate_request_json(request_to_json(_request()), PeriodInput) == ()


def test_three_independent_errors_are_returned_with_their_paths() -> None:
    """A bad date, a rejected contract and a rejected event: three errors."""
    payload = _payload()
    request = payload["request"]["fields"]
    request["payment_date"] = {"$date": "2026-02-30"}
    contract = request["employment"]["fields"]["contract_type"]["fields"]
    contract["months_elapsed"] = -1
    events = request["facts"]["fields"]["events"]["$tuple"]
    events[1]["fields"]["hours"] = {"$decimal": "-2"}
    errors = validate_request_json(json.dumps(payload), PeriodInput)
    assert [error.field for error in errors] == [
        "PeriodInput.employment.contract_type.months_elapsed",
        "PeriodInput.facts.events[1].hours",
        "PeriodInput.payment_date",
    ]
    assert all(error.code == "invalid_input" for error in errors)


def test_a_text_that_cannot_be_read_is_one_error_without_a_field() -> None:
    """No value can be read from text that is not a request of the kind."""
    (not_json,) = validate_request_json("not json", PeriodInput)
    (other_kind,) = validate_request_json(request_to_json(_request()), TaxYearPlan)
    assert not_json.field is None
    assert other_kind.field is None


@pytest.mark.parametrize("facts", [False, True], ids=["request", "facts"])
def test_a_field_the_run_sets_is_refused(facts: bool) -> None:
    """The days without commissions are read from the events, not stated."""
    payload = _payload()
    fields = payload["request"]["fields"]
    if facts:
        fields = fields["facts"]["fields"]
    fields["days_without_commissions"] = {"$tuple": [{"$date": "2026-03-10"}]}
    errors = validate_request_json(json.dumps(payload), PeriodInput)
    assert [error.code for error in errors] == ["invalid_input"]
    assert "days_without_commissions" in str(errors[0])


def _year_payload() -> dict[str, Any]:
    plan = CompetenceYearPlan(
        year=2026,
        employment=_request().employment,
        employer=EmployerProfile(headcount=Headcount(50)),
        periods={12: PeriodFacts(regione="IT-25")},
        payment_dates={12: date(2026, 12, 28)},
    )
    payload: dict[str, Any] = json.loads(request_to_json(plan))
    return payload


@pytest.mark.parametrize("field", ["payment_dates", "periods"])
@pytest.mark.parametrize("first", [0, 1])
def test_a_key_given_twice_is_refused_in_either_order(field: str, first: int) -> None:
    """Two values for December: an error at the second, never the last one wins."""
    payload = _year_payload()
    fields = payload["request"]["fields"]
    (pair,) = fields[field]["$map"]
    other = (
        {"$date": "2027-01-13"}
        if field == "payment_dates"
        else json.loads(request_to_json(_request()))["request"]["fields"]["facts"]
    )
    pairs = [pair, [12, other]]
    fields[field]["$map"] = [pairs[first], pairs[1 - first]]
    text = json.dumps(payload)

    errors = validate_request_json(text, CompetenceYearPlan)

    assert [error.field for error in errors] == [f"CompetenceYearPlan.{field}[1]"]
    assert "a second time" in str(errors[0])
    with pytest.raises(InvalidInputError, match="a second time"):
        request_from_json(text, CompetenceYearPlan)


def test_a_month_and_its_run_id_are_still_one_run() -> None:
    """12 and "2026-12-regular" are different keys the plan finds equal."""
    payload = _year_payload()
    fields = payload["request"]["fields"]
    (pair,) = fields["payment_dates"]["$map"]
    fields["payment_dates"]["$map"] = [pair, ["2026-12-regular", pair[1]]]

    errors = validate_request_json(json.dumps(payload), CompetenceYearPlan)

    assert len(errors) == 1
    assert "twice" in str(errors[0])
