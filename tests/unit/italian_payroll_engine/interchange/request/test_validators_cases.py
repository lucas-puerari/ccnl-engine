"""Every error of a request in JSON, read against its kind."""

from __future__ import annotations

from italian_payroll_engine.inputs import request_to_json
from italian_payroll_engine.interchange.request.validators import validate_request_json
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_TEXT = request_to_json(period(commercio_l4(), 3))


def test_a_valid_request_has_no_error() -> None:
    """Read as the kind it was written from."""
    assert validate_request_json(_TEXT, PeriodInput) == ()


def test_a_request_of_another_kind_is_one_error() -> None:
    """A month is not a tax year."""
    (error,) = validate_request_json(_TEXT, TaxYearPlan)

    assert error.field is None
