"""The interest of a TFR paid late (Commercio art. 255)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_fraction(rate: str) -> None:
    """2% is 0.02."""
    with pytest.raises(InvalidInputError) as e:
        TerminationTFREvent(date(2026, 3, 31), official_rate=Decimal(rate))
    assert e.value.field == "TerminationTFREvent.official_rate"
