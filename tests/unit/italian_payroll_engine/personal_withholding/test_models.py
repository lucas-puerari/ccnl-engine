"""Validation of amounts withheld to date."""

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.models import WithheldToDate


@pytest.mark.parametrize(
    ("withholding_id", "withheld", "field"),
    [
        (" ", Decimal(0), "WithheldToDate.withholding_id"),
        ("id", Decimal("-0.01"), "WithheldToDate.withheld"),
    ],
)
def test_invalid_withheld_to_date(
    withholding_id: str, withheld: Decimal, field: str
) -> None:
    """The identifier is nonblank and the amount is nonnegative."""
    with pytest.raises(InvalidInputError) as error:
        WithheldToDate(withholding_id, withheld)
    assert error.value.field == field
    assert error.value.feature == "personal_withholdings"


def test_zero_withheld_is_valid() -> None:
    """A withholding can have nothing withheld yet."""
    assert WithheldToDate("id", Decimal(0)).withheld == Decimal(0)
