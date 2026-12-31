"""Signed ABI art. 78(6-7), PDF p. 196: extended missions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("grade", "ordinary", "reduced"),
    [
        ("1e2A", "62.75", "53.34"),
        ("3A1", "79.40", "67.49"),
        ("QD1", "133.67", "113.62"),
    ],
)
def test_extended_mission_discounts_only_after_written_notice(
    grade: str, ordinary: str, reduced: str
) -> None:
    """The signed 15% reduction: 79.40 * 0.85 = 67.49 at 3A1.

    For QD1, EUR 133.67 * 0.85 = EUR 113.62, half-up to cents.
    Caller certifies that art. 78's written notice and day threshold hold.
    """

    def per_diem(certified: bool) -> Decimal:
        result = commercio_run(
            TravelAllowanceEvent(
                date(2026, 3, 9),
                days=6,
                outside_municipality=True,
                meals_lodging="none",
                hours_away=Decimal(24),
                mission_over_month=certified,
            ),
            ccnl_id="bancari-abi",
            level_code=grade,
        )
        return next(
            item.amount
            for item in result.pay_items
            if item.kind == "travel_allowance_item"
        )

    days = 1 if grade.startswith("QD") else 6
    assert per_diem(False) == Decimal(ordinary) * days
    assert per_diem(True) == Decimal(reduced) * days
