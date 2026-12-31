"""Joint AIOP-ARIS CCNL of 8 October 2020, Annex 6, Art. 68 (PDF p. 133)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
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
