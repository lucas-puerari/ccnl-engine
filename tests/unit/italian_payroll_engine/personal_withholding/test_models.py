"""Validation of amounts withheld to date."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.models import WithheldToDate


@pytest.mark.parametrize(
    ("withholding_id", "withheld"),
    [(" ", Decimal(0)), ("id", Decimal("-0.01"))],
)
def test_invalid_withheld_to_date(withholding_id: str, withheld: Decimal) -> None:
    """The identifier is nonblank and the amount is nonnegative."""
    with pytest.raises(InvalidInputError):
        WithheldToDate(withholding_id, withheld)


def test_zero_withheld_is_valid() -> None:
    """A withholding can have nothing withheld yet."""
    assert WithheldToDate("id", Decimal(0)).withheld == Decimal(0)
