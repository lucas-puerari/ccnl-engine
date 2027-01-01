"""Validation of contract roles."""

import pytest

from italian_payroll_engine.employment.contract.types import _role
from italian_payroll_engine.errors import InvalidInputError


def test_invalid_role_reports_employment_feature() -> None:
    """Invalid roles identify the employment facts capability."""
    with pytest.raises(InvalidInputError) as error:
        _role("", "role")
    assert error.value.feature == "employment_facts"
