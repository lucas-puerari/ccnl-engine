"""Signed ABI coordinated text, annex 7, PDF p. 306: small-city diarie."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _diaria_days(level: str) -> int:
    """Of six days in a month, the areas get six diarie, a quadro only the sixth.

    Returns:
        The days paid with the diaria.
    """
    return 1 if level.startswith("QD") else 6


@pytest.mark.parametrize(
    ("level", "daily"),
    [("1e2A", "62.75"), ("3A1", "79.40"), ("QD1", "133.67")],
)
def test_small_city_travel_by_area(level: str, daily: str) -> None:
    """Annex 7 p. 306: six days in a centre under 200,001 inhabitants.

    The printed quadro amount is EUR 133.665. DECLARED READING: round
    half up to EUR 133.67 per day, EUR 0.01 more than half-even.
    The other two rates are exact cents.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=6,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(24),
    )
    result = commercio_run(trip, ccnl_id="bancari-abi", level_code=level)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(daily) * _diaria_days(level)]


@pytest.mark.parametrize(("grade", "expected"), [("3A1", "476.40"), ("QD1", "283.67")])
def test_domestic_mission_receipts_then_diaria(grade: str, expected: str) -> None:
    """Art. 78(2-3): six days in the month.

    3A1: 6 x 79.40 = 476.40. QD1: five receipts of 30 and one diaria of 133.67.
    """
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=6,
        outside_municipality=True,
        meals_lodging="none",
        documented_expenses=Decimal(30),
    )
    result = commercio_run(trip, ccnl_id="bancari-abi", level_code=grade)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(expected)]


def test_domestic_mission_counts_prior_long_range_days_only() -> None:
    """A 25 km trip does not count; a quadro has five receipt days and one diaria."""
    short = TravelAllowanceEvent(
        date(2026, 3, 1), 2, True, "none", distance_km=Decimal(25)
    )
    prior = TravelAllowanceEvent(
        date(2026, 3, 4),
        5,
        False,
        "none",
        distance_km=Decimal(26),
        documented_expenses=Decimal(80),
    )
    sixth = TravelAllowanceEvent(date(2026, 3, 9), 1, True, "none")
    result = commercio_run(short, prior, sixth, ccnl_id="bancari-abi", level_code="QD1")
    items = [item for item in result.pay_items if isinstance(item, TravelAllowanceItem)]
    assert [item.amount for item in items] == [
        Decimal(0),
        Decimal("400.00"),
        Decimal("133.67"),
    ]
    assert items[1].exempt_amount == Decimal(0)


@pytest.mark.parametrize(
    ("level", "city_population", "daily"),
    [
        ("1e2A", 200001, "69.02"),
        ("1e2A", 500001, "75.30"),
        ("1e2A", 1000001, "81.57"),
        ("3A1", 200001, "87.34"),
        ("3A1", 500001, "95.29"),
        ("3A1", 1000001, "103.22"),
        ("QD1", 200001, "147.03"),
        ("QD1", 500001, "160.40"),
        ("QD1", 1000001, "173.76"),
    ],
)
def test_larger_city_amount_selected_from_population(
    level: str, city_population: int, daily: str
) -> None:
    """Annex 7 p. 306: area and town size select the printed daily rate."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=6,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(24),
        destination_population=city_population,
    )
    result = commercio_run(trip, ccnl_id="bancari-abi", level_code=level)
    assert [
        item.amount for item in result.pay_items if item.kind == "travel_allowance_item"
    ] == [Decimal(daily) * _diaria_days(level)]
