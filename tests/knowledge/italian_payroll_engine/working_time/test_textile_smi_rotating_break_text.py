"""SMI art. 38, signed 2022 PDF pp. 57-58.

An eight-hour squad day includes a paid half-hour break. Level 3 in
March 2026 earns EUR 1,853.17 monthly and a shift premium of
8 x 1,853.17 / 173 x 0.0138 = EUR 1.18, including the break.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_a_shift_includes_its_paid_half_hour_break() -> None:
    """The premium covers eight paid hours, not seven and a half."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY),
        ),
    )
    assert result.period_gross == Decimal("1854.35")
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal("1.18")
    ]
