"""An advance consumes the last arrears events first, only up to the amount due."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.una_tantum.rules import _deduct_advance
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent


@pytest.mark.parametrize(
    ("advance", "amounts", "remaining"),
    [
        ("0", ["65", "65"], "0"),
        ("0.01", ["65", "64.99"], "0"),
        ("25", ["65", "40"], "0"),
        ("65", ["65"], "0"),
        ("130", [], "0"),
        ("130.01", [], "0.01"),
    ],
)
def test_advance_deducts_from_latest_event(
    advance: str, amounts: list[str], remaining: str
) -> None:
    """Two EUR 65 events cover below, at and above EUR 130 of advances."""
    events = tuple(ArrearsEvent(date(2024, 4, 1), Decimal(65)) for _ in range(2))
    adjusted, balance = _deduct_advance(events, Decimal(advance))
    assert [event.amount for event in adjusted] == [Decimal(x) for x in amounts]
    assert balance == Decimal(remaining)
