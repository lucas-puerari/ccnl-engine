"""Comparto Sanità Arts. 90-91, signed 2 November 2022, PDF pp. 132-134."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DocumentedRefund,
    OvertimeEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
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


def test_approved_offsite_transport_receipts() -> None:
    """Art. 90 c. 2, PDF p. 133: repay a EUR 7 ticket and a EUR 35 approved taxi."""
    refund = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(
            "offsite_transport", Decimal(42), Decimal(42)
        ),
    )
    result = run(3, refund)
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))

    assert (item.amount, item.taxable_amount) == (Decimal(42), Decimal(0))
    assert gross_before_public_tfr(result) == Decimal("2340.21")
    (decision,) = (
        d for d in result.decisions if d.reason_code == "documented_expense_refund"
    )
    assert decision.source is not None


def test_offsite_round_trip_time_counts_once() -> None:
    """Art. 90 c. 3, PDF p. 133: count both legs, without paying regular time twice.

    Of the two one-hour legs of an approved trip, one fits in the shift and
    one extends it: 2298.21 plus 2076.58 x 13/12 / 156 x 1.15 = 2314.79.
    """
    ordinary = run(3)
    with_return = run(3, OvertimeEvent(_DAY, Decimal(1)))

    assert gross_before_public_tfr(ordinary) == Decimal("2298.21")
    assert paid(with_return, "_evt0") == Decimal("16.58")
    assert gross_before_public_tfr(with_return) == Decimal("2314.79")
