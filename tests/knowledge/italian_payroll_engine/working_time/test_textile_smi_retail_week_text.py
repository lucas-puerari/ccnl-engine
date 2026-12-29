"""Protocol 5, signed 2022 PDF p. 183: retail's ordinary week is 40 hours.

One additional day hour after forty in March 2026 at level 3 earns
EUR 1,853.17 / 173 x 1.35 = EUR 14.46 (art. 36, PDF p. 56).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_a_retail_hour_beyond_forty_uses_the_first_overtime_tier() -> None:
    """The retail protocol keeps forty as the ordinary weekly threshold."""
    month = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10), Decimal(1), weekly_hours_before=Decimal(40)
            ),
        ),
    )
    assert sum(
        (item.amount for item in month.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("14.46")
