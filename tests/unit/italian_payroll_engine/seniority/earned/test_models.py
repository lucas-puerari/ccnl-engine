"""Validation of already earned seniority increments."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.earned.models import EarnedIncrements


@pytest.mark.parametrize(
    ("count", "monthly", "field"),
    [
        (-1, Decimal(0), "EarnedIncrements.count"),
        (0, Decimal("-0.01"), "EarnedIncrements.monthly"),
    ],
)
def test_invalid_earned_increments(count: int, monthly: Decimal, field: str) -> None:
    """Both count and monthly amount must be nonnegative."""
    with pytest.raises(InvalidInputError) as error:
        EarnedIncrements(count, monthly)
    assert error.value.field == field
    assert error.value.feature == "employment_facts"
