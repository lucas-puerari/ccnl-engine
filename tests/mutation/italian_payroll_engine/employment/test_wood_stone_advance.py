"""Validate the employer-confirmed one-off advance at the public boundary."""

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.employment.inputs import Employment
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent


def _employment(value: object) -> Employment:
    """Build the wood level D input with one advance.

    Returns:
        The validated employment input.
    """
    return Employment(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        contract_type=Permanent(),
        una_tantum_advance=cast("Decimal | None", value),
    )


@pytest.mark.parametrize(
    "invalid",
    ["25", object(), [25], 1.5, True, Decimal("NaN"), Decimal("-0.01")],
)
def test_advance_rejects_invalid_values(invalid: object) -> None:
    """Wrong input types and negative or nonfinite amounts never post."""
    with pytest.raises(InvalidInputError, match=r"Employment\.una_tantum_advance"):
        _employment(invalid)


@pytest.mark.parametrize("value", [None, Decimal(0), Decimal("0.01"), Decimal(25)])
def test_advance_accepts_optional_nonnegative_decimal(value: Decimal | None) -> None:
    """The lower boundary and employer's EUR 25 are preserved exactly."""
    assert _employment(value).una_tantum_advance == value
