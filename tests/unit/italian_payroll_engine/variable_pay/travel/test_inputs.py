"""Validation of travel events and approved documented refunds."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import FuelMileage
from italian_payroll_engine.variable_pay.travel.inputs import (
    DocumentedRefund,
    TravelAllowanceEvent,
)

_D = Decimal
_DAY = date(2026, 3, 10)
_REFUND = DocumentedRefund("expense", _D(10), _D(5))
_FUEL = FuelMileage(fuel_price=_D("1.8"), tolls=_D(6), exempt_limit=_D(50))


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"event_date": None}, "event_date"),
        ({"days": 0}, "days"),
        ({"daily_amount": _D(0)}, "daily_amount"),
        ({"trip_pay": _D(0)}, "trip_pay"),
        ({"mileage_reimbursement": _D(0)}, "mileage_reimbursement"),
        ({"daily_amount": _D(1), "mileage_reimbursement": _D(1)}, "daily_amount"),
        ({"documented_refund": _REFUND, "daily_amount": _D(1)}, "documented_refund"),
        ({"trasfertista": True}, "trasfertista"),
        ({"fuel_mileage": _FUEL, "distance_km": _D(10), "days": 2}, "fuel_mileage"),
        ({"fuel_mileage": _FUEL}, "distance_km"),
        ({"fuel_mileage": _FUEL, "distance_km": _D(0)}, "distance_km"),
        ({"host_province": "invalid"}, "host_province"),
        ({"hours_away": _D(-1)}, "hours_away"),
        ({"hours_away": _D(25)}, "hours_away"),
        ({"relocation_exempt_used": _D(-1)}, "relocation_exempt_used"),
        ({"dependants": 21, "relocation": True}, "dependants"),
        ({"sick_days": None}, "sick_days"),
        ({"overnight": 1}, "overnight"),
        ({"company_dormitory": 1}, "company_dormitory"),
        ({"reduced_diaria": "unknown"}, "reduced_diaria"),
        ({"rest_day_part": 1}, "rest_day_part"),
        ({"abroad": 1}, "abroad"),
        ({"meals_lodging": "invalid"}, "meals_lodging"),
        ({"tfr_base": "invalid"}, "tfr_base"),
        ({"dependent_children": 1}, "relocation"),
        ({"not_travelled": True, "outside_municipality": True}, "not_travelled"),
        ({"special_mission": True, "mileage_reimbursement": _D(1)}, ""),
        ({"special_mission": True, "daily_amount": _D(1)}, ""),
        ({"special_mission": True, "documented_refund": _REFUND}, ""),
    ],
)
def test_invalid_event_has_structured_field_and_feature(
    changes: dict[str, Any], field: str
) -> None:
    """Rejected facts identify the event field and travel feature."""
    values: dict[str, Any] = {
        "event_date": _DAY,
        "days": 1,
        "outside_municipality": False,
        "meals_lodging": "none",
    }
    values.update(changes)
    with pytest.raises(InvalidInputError) as caught:
        TravelAllowanceEvent(**values)
    assert caught.value.field == "TravelAllowanceEvent" + (f".{field}" if field else "")
    assert caught.value.feature == "travel_allowance"
    if changes.get("daily_amount") == _D(1) and "mileage_reimbursement" in changes:
        assert (
            str(caught.value)
            == "state the mileage refund separately from a daily allowance"
        )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"code": ""}, "code"),
        ({"amount": _D(0)}, "amount"),
        ({"amount": _D(-1)}, "amount"),
        ({"exempt_amount": _D(-1)}, "exempt_amount"),
    ],
)
def test_invalid_refund_has_structured_field_and_feature(
    changes: dict[str, Any], field: str
) -> None:
    """Refund costs are positive and the exempt portion is nonnegative."""
    values: dict[str, Any] = {
        "code": "expense",
        "amount": _D(10),
        "exempt_amount": _D(0),
    }
    values.update(changes)
    with pytest.raises(InvalidInputError) as caught:
        DocumentedRefund(**values)
    assert caught.value.field == f"DocumentedRefund.{field}"
    assert caught.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    "changes",
    [
        {"destination_population": 0},
        {"relocation": True, "dependants": 20},
        {"overnight": True, "company_dormitory": True},
        {"reduced_diaria": "continuous"},
        {"reduced_diaria": "non_continuous"},
    ],
)
def test_valid_event_boundaries(changes: dict[str, Any]) -> None:
    """Zero inhabitants, twenty dependants and an overnight fact are valid."""
    event = TravelAllowanceEvent(_DAY, 1, False, "none", **changes)
    for key, value in changes.items():
        assert getattr(event, key) == value
