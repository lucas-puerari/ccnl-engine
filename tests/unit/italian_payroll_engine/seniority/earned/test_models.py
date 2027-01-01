"""Validation of already earned seniority increments."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.earned.models import EarnedIncrements


@pytest.mark.parametrize(
    ("count", "monthly"),
    [(-1, Decimal(0)), (0, Decimal("-0.01"))],
)
def test_invalid_earned_increments(count: int, monthly: Decimal) -> None:
    """Both count and monthly amount must be nonnegative."""
    with pytest.raises(InvalidInputError):
        EarnedIncrements(count, monthly)
