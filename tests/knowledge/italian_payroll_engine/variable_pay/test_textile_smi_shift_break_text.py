"""SMI art. 38, signed 2022 PDF pp. 57-58, piecework shift break.

Each qualifying shift grants a paid half-hour break. For a pieceworker
whose hourly profit realized on actual work was EUR 1.50, one shift's
break earns 0.5 x EUR 1.50 = EUR 0.75 of additional piecework profit;
two shifts earn EUR 1.50. The ordinary shift-break salary is already in
the monthly salary and must not be added again.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import PieceworkEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(("shifts", "expected"), [("1", "0.75"), ("2", "1.50")])
def test_a_pieceworker_keeps_half_an_hour_of_realized_profit(
    shifts: str, expected: str
) -> None:
    """One event hour represents one actually taken half-hour shift break."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            PieceworkEvent(
                date(2026, 3, 10),
                Decimal(shifts),
                Decimal(0),
                "shift_break",
                average_profit=Decimal("1.50"),
            ),
        ),
    )
    bonus = sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.endswith("_piecework_minimum")
        ),
        Decimal(0),
    )
    assert bonus == Decimal(expected)
