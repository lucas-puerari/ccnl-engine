"""Contoterzismo, art. 25 (signed PDF p. 26; CAI copy p. 36).

The daily rates are 16 through 15 km, 28 through 30 km, 38 through
50 km and 44 above 50 km. Two days pay 32, 56, 76 or 88 euro.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("km", "amount"),
    [
        ("15", "32.00"),
        ("16", "56.00"),
        ("30", "56.00"),
        ("31", "76.00"),
        ("50", "76.00"),
        ("51", "88.00"),
    ],
)
def test_two_days_of_travel_by_distance(km: str, amount: str) -> None:
    """The art. 25 minimum is paid for each day of effective work."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=2,
        outside_municipality=True,
        meals_lodging="both",
        distance_km=Decimal(km),
        tfr_base="none",
    )
    result = regular_period(
        ccnl_id="contoterzismo-caiagromec", level_code="1", month=3, events=(trip,)
    )
    assert sum(i.amount for i in result.pay_items if "_evt0" in i.item_id) == Decimal(
        amount
    )
