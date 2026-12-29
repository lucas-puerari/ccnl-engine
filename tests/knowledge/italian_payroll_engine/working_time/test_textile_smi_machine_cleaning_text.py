"""SMI art. 87, signed 2022 PDF p. 92: machine cleaning beyond hours.

The cleaning hour beyond the ordinary workday at level 3 earns EUR 10.71
ordinary pay (1,853.17 / 173) and EUR 3.75 at the 35% overtime rate:
EUR 14.46 total. Cleaning within the ordinary day receives no overtime.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_machine_cleaning_after_ordinary_hours_is_overtime() -> None:
    """The caller certifies that cleaning begins after the scheduled shift."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("14.46")
