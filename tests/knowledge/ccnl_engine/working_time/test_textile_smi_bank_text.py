"""SMI art. 37 (signed 2022 PDF p. 57), banked overtime.

At level 3 in March 2026 the hourly ERN is EUR 1,853.17 / 173.
Four banked weekday hours of the first five pay only their 35% premium:
4 x 1,853.17 / 173 x .35 = EUR 15.00, not the ordinary hour.
Two banked hours after five weekly overtime hours pay 45%: EUR 9.64.
The six ordinary hours go to the account, not to today's gross.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_two_tiers_keep_their_own_premium_when_banked() -> None:
    """The second tier must not inherit the 35% rate of the first."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10),
                Decimal(4),
                banked=True,
                weekly_hours_before=Decimal(40),
            ),
            OvertimeEvent(
                date(2026, 3, 11),
                Decimal(2),
                banked=True,
                weekly_hours_before=Decimal(45),
            ),
        ),
    )
    assert [item.amount for item in result.pay_items if "_evt" in item.item_id] == [
        Decimal("15.00"),
        Decimal("9.64"),
    ]
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(6)
