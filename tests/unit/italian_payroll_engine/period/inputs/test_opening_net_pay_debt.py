"""Importing a net pay debt into the opening state."""

from __future__ import annotations

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import OpeningBalances


@pytest.mark.parametrize(
    "amount",
    [Decimal("-0.01"), Decimal("Infinity"), Decimal("NaN"), Decimal("100.005"), 1],
)
def test_invalid_opening_amount_is_rejected(amount: object) -> None:
    """A caller must supply a finite non-negative Decimal in cents."""
    with pytest.raises(InvalidInputError, match=r"OpeningBalances\.net_pay_debt"):
        OpeningBalances(
            tax_year=2026,
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
            net_pay_debt=cast("Decimal", amount),
        )
