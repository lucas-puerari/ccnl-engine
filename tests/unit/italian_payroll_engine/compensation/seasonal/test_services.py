"""Who the CCNL Turismo owes the seasonal supplement, and what a run says."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_share(rate: str) -> None:
    """From 0 to 1, both included."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.seasonal_rate"):
        EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(rate))
    for edge in ("0", "1"):
        profile = EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(edge))
        assert profile.seasonal_rate == Decimal(edge)
