"""Caller-supplied amounts have a distinct decision from a computed price."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import DecisionOrigin
from italian_payroll_engine.events import (
    AbsenceEvent,
    BilateralFundEvent,
    BoardTakenEvent,
    TerminationTFREvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.period.decision.override.services import (
    caller_supplied_decisions,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("event", "capability", "reason", "fields", "amount"),
    [
        (
            BilateralFundEvent(_DAY, Decimal(7), Decimal(9)),
            "bilateral_funds",
            "caller_supplied_amount",
            "employee_amount,employer_amount",
            Decimal(7 + 9),
        ),
        (
            TravelAllowanceEvent(
                _DAY,
                days=3,
                outside_municipality=True,
                meals_lodging="none",
                daily_amount=Decimal("17.45"),
            ),
            "travel_allowance",
            "caller_supplied_amount",
            "daily_amount",
            3 * Decimal("17.45"),
        ),
        (
            BoardTakenEvent(
                _DAY,
                meals=2,
                breakfasts=1,
                overnights=1,
                meal_price=Decimal("1.35"),
                breakfast_price=Decimal("0.80"),
            ),
            "board_price",
            "caller_supplied_amount",
            "meal_price,breakfast_price",
            2 * Decimal("1.35") + Decimal("0.80"),
        ),
        (
            AbsenceEvent(_DAY, Decimal(3), hourly_rate=Decimal("12.50")),
            "absence",
            "caller_supplied_rate",
            "hourly_rate",
            -3 * Decimal("12.50"),
        ),
        (
            TerminationTFREvent(_DAY, separate_tax_rate=Decimal("0.23")),
            "termination_tfr",
            "caller_override",
            "separate_tax_rate",
            None,
        ),
    ],
)
def test_caller_decision_prices_only_what_the_caller_stated(
    event: WorkEvent, capability: str, reason: str, fields: str, amount: Decimal | None
) -> None:
    """Sum stated shares and units, preserve an absence's sign and omit unknown TFR."""
    ccnl = load_ccnl("commercio-confcommercio")
    (decision,) = caller_supplied_decisions((event,), ccnl, "4")
    assert decision.capability == capability
    assert decision.reason_code == reason
    assert decision.inputs["fields"] == fields
    assert decision.amount == amount
    assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
    assert decision.source is None
    assert decision.rule == f"request:events[0].{type(event).__name__}"
