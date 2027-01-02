"""The facts of a trasferta event that exclude or need one another."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import (
    DocumentedRefund,
    TravelAllowanceEvent,
)

_D = Decimal
_REFUND = DocumentedRefund("expense", _D(10), _D(0))
_ONE_PAYMENT = "state a special mission, meal receipts or a separate payment, not both"
_TRANSFER = "the family and the used exemption are facts of a transfer"
_TRIPS = "the agreed pay of the trips needs the flat trasferta it holds"


def _event(**changes: Any) -> TravelAllowanceEvent:  # noqa: ANN401
    values: dict[str, Any] = {
        "event_date": date(2026, 3, 10),
        "days": 1,
        "outside_municipality": True,
        "meals_lodging": "none",
        **changes,
    }
    return TravelAllowanceEvent(**values)


@pytest.mark.parametrize(
    ("changes", "field", "message"),
    [
        ({"trip_pay": _D(1)}, ".daily_amount", _TRIPS),
        ({"hourly_service": "a", "daily_amount": _D(1)}, "", _ONE_PAYMENT),
        ({"hourly_service": "a", "special_mission": True}, "", _ONE_PAYMENT),
        ({"hourly_service": "a", "eligible_meal_expenses": _D(1)}, "", _ONE_PAYMENT),
        ({"hourly_service": "a", "documented_refund": _REFUND}, "", _ONE_PAYMENT),
        ({"hourly_service": "a", "mileage_reimbursement": _D(1)}, "", _ONE_PAYMENT),
        ({"dependants": 1}, ".relocation", _TRANSFER),
        ({"dependent_children": 1}, ".relocation", _TRANSFER),
        ({"relocation_exempt_used": _D(1)}, ".relocation", _TRANSFER),
        ({"relocation_scope": "region"}, ".relocation", _TRANSFER),
    ],
)
def test_competing_facts_are_named(
    changes: dict[str, Any], field: str, message: str
) -> None:
    """The error names the field, the feature and what to state."""
    with pytest.raises(InvalidInputError) as caught:
        _event(**changes)

    assert str(caught.value) == message
    assert caught.value.field == f"TravelAllowanceEvent{field}"
    assert caught.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"hourly_service": ""}, "hourly_service"),
        ({"relocation": True, "relocation_scope": "moon"}, "relocation_scope"),
    ],
)
def test_an_unknown_code_is_rejected(changes: dict[str, Any], field: str) -> None:
    """An empty service and a distance out of the four."""
    with pytest.raises(InvalidInputError) as caught:
        _event(**changes)

    assert caught.value.field == f"TravelAllowanceEvent.{field}"
    assert caught.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    "changes",
    [
        {"trip_pay": _D(1), "daily_amount": _D(1)},
        {"hourly_service": "away", "mission_hours": _D(80)},
        {"special_mission": True},
        {"eligible_meal_expenses": _D(1)},
        {"relocation": True, "relocation_scope": "next_region", "dependants": 1},
        {"relocation": True},
        {},
    ],
)
def test_facts_that_hold_together(changes: dict[str, Any]) -> None:
    """One payment mode at a time, and the facts of a transfer on a transfer."""
    event = _event(**changes)

    assert {name: getattr(event, name) for name in changes} == changes
