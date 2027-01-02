"""Direct checks of separately stated fuel travel claims."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import FuelMileage, TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.inputs import _check_fuel_mileage

_DAY = date(2026, 3, 10)
_AGREEMENT = "sanita-privata-aiop-aris"
_BASE = TravelAllowanceEvent(_DAY, 1, True, "none", distance_km=Decimal(100))
_FUEL = FuelMileage(
    fuel_price=Decimal("1.8"), tolls=Decimal(6), exempt_limit=Decimal(50)
)


def test_fuel_inputs_need_a_separate_documented_journey() -> None:
    """An optional fuel claim cannot be duplicated, batched or lack kilometres."""
    _check_fuel_mileage(_BASE)
    _check_fuel_mileage(replace(_BASE, fuel_mileage=_FUEL))
    with pytest.raises(InvalidInputError, match="distance_km"):
        replace(_BASE, fuel_mileage=_FUEL, distance_km=None)
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=_FUEL, days=2)
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=_FUEL, daily_amount=Decimal(15))
    with pytest.raises(InvalidInputError, match="one journey"):
        replace(_BASE, fuel_mileage=False)  # type: ignore[arg-type]
