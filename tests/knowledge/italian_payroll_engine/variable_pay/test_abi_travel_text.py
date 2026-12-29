"""Signed ABI coordinated text, annex 7, PDF p. 306: small-city diarie."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "daily"),
    [("1e2A", "62.75"), ("3A1", "79.40"), ("QD1", "133.67")],
)
def test_small_city_travel_by_area(level: str, daily: str) -> None:
    """Annex 7 p. 306: one day in a centre under 200,001 inhabitants.

    The printed quadro amount is EUR 133.665. DECLARED READING: round
    half up to EUR 133.67 per day, EUR 0.01 more than half-even.
    The other two rates are exact cents.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(24),
    )
    result = commercio_run(trip, ccnl_id="bancari-abi", level_code=level)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(daily)]


@pytest.mark.parametrize(
    ("level", "city_population", "daily"),
    [
        ("1e2A", "200001-500000", "69.02"),
        ("1e2A", "500001-1000000", "75.30"),
        ("1e2A", "over-1000000", "81.57"),
        ("3A1", "200001-500000", "87.34"),
        ("3A1", "500001-1000000", "95.29"),
        ("3A1", "over-1000000", "103.22"),
        ("QD1", "200001-500000", "147.03"),
        ("QD1", "500001-1000000", "160.40"),
        ("QD1", "over-1000000", "173.76"),
    ],
)
def test_larger_city_amount_stated_by_caller(
    level: str, city_population: str, daily: str
) -> None:
    """Annex 7 p. 306: employer supplies city band's daily_amount.

    The area and centre size select the printed amount in the event; for a
    centre of 200,001-500,000, third area pays EUR 87.34, not EUR 79.40.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal(daily),
    )
    result = commercio_run(trip, ccnl_id="bancari-abi", level_code=level)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(daily)]
