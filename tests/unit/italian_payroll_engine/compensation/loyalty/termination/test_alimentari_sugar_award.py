"""The early end of the sugar award: the permanent incapacity of punto 25."""

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
)
from italian_payroll_engine.errors import InvalidInputError


def test_permanent_incapacity_is_a_bool() -> None:
    """Any other value is rejected."""
    with pytest.raises(InvalidInputError, match="permanent_incapacity"):
        EmploymentPeriod(started_on=date(2001, 4, 15), permanent_incapacity="yes")  # type: ignore[arg-type]
