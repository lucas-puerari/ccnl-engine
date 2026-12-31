"""Comparto Sanità Art. 91, signed 2 November 2022, PDF pp. 133-134."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")
_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("hours", "receipts", "amount"),
    [("8", "30", "22.26"), ("12", "18", "18"), ("13", "60", "44.26")],
    ids=["one-meal-cap", "actual-cost", "two-meal-cap"],
)
def test_approved_meals_use_the_documented_cost_with_a_cap(
    hours: str, receipts: str, amount: str
) -> None:
    """One short mission caps at 22.26; after 12 hours the cap is 44.26."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "one",
        mission_hours=Decimal(hours),
        distance_km=Decimal(60),
        eligible_meal_expenses=Decimal(receipts),
    )

    assert paid(run(3, event), "_evt0") == Decimal(amount)


def test_special_mission_uses_the_daily_amount_instead_of_receipts() -> None:
    """Art. 91 c. 3: two approved days at 25.82 each cost 51.64."""
    event = TravelAllowanceEvent(_DAY, 2, True, "none", special_mission=True)

    assert paid(run(3, event), "_evt0") == Decimal("51.64")
