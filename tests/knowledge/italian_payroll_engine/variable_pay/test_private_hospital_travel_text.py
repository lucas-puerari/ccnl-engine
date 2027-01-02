"""Joint AIOP-ARIS CCNL of 8 October 2020, Annex 6, Art. 68 (PDF p. 133)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import FuelMileage, TravelAllowanceEvent
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("meals", "overnight", "expected"),
    [(2, False, "32.84"), (0, True, "32.84"), (2, True, "65.68")],
    ids=["two-meals", "overnight", "both"],
)
def test_rehab_mission_meal_and_overnight_quotas(
    meals: int, overnight: bool, expected: str
) -> None:
    """Eligible mission 100 km away: 16.42 for each meal, 32.84 for the night."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
        distance_km=Decimal(100),
    )
    result = commercio_run(trip, ccnl_id="sanita-privata-aiop-aris", level_code="A1")
    (item,) = (i for i in result.pay_items if i.kind == "travel_allowance_item")
    assert item.amount == Decimal(expected)


@pytest.mark.parametrize(
    ("meals", "overnight", "gross", "taxable"),
    [(0, False, "2.19", "0.00"), (2, True, "67.87", "21.39")],
    ids=["breakfast-only", "with-board"],
)
def test_rehab_breakfast_is_separate_from_lunch_and_dinner(
    meals: int, overnight: bool, gross: str, taxable: str
) -> None:
    """One breakfast is 2.19; with 2 x 16.42 + 32.84 the total is 67.87."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        meals=meals,
        overnight=overnight,
        breakfast=True,
        distance_km=Decimal(100),
    )
    result = commercio_run(trip, ccnl_id="sanita-privata-aiop-aris", level_code="D")
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    assert item.amount == Decimal(gross)
    assert item.taxable_amount == Decimal(taxable)


def test_approved_private_car_reimburses_a_fifth_of_fuel_and_tolls() -> None:
    """100 km x 1.80 / 5 + 6 = 42; documented exemption is 40 in this example."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        distance_km=Decimal(100),
        fuel_mileage=FuelMileage(
            fuel_price=Decimal("1.80"), tolls=Decimal(6), exempt_limit=Decimal(40)
        ),
    )
    result = commercio_run(trip, ccnl_id="sanita-privata-aiop-aris", level_code="D")
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    assert item.amount == Decimal(42)
    assert item.taxable_amount == Decimal(2)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    (inps,) = (d for d in result.decisions if d.capability == "inps_employee")
    assert tfr.inputs["base"] == Decimal("1953.87")
    assert inps.inputs["actual_base"] == Decimal("1955.87")
