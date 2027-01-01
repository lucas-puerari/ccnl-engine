"""Validation of collective dismissal facts."""

import pytest

from italian_payroll_engine.employment.period.collective.models import (
    CollectiveDismissal,
)
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize("field", ["union_agreement", "cigs_employer"])
def test_invalid_flag_reports_employment_feature(field: str) -> None:
    """Both flags identify the capability that rejected them."""
    values: dict[str, object] = {"union_agreement": True, "cigs_employer": False}
    values[field] = None
    with pytest.raises(InvalidInputError) as error:
        CollectiveDismissal(**values)  # type: ignore[arg-type]
    assert error.value.field == f"CollectiveDismissal.{field}"
    assert error.value.feature == "employment_facts"
