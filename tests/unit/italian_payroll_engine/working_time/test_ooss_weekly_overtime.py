"""OOSS art. 18: 15% from the 41st to the 48th weekly hour, 20% past the 48th.

At EUR 10 an hour, 10 overtime hours after 40 worked: 8 x 11.50 + 2 x 12.00 =
92.00 + 24.00 = 116.00.  Starting at 46: 2 x 11.50 + 3 x 12.00 = 59.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate


@pytest.mark.parametrize(
    ("hours_before", "hours", "expected"),
    [("40", "10", "116.00"), ("46", "5", "59.00"), ("40", "8", "92.00")],
    ids=["40-50", "46-51", "40-48"],
)
def test_the_48th_hour_splits_the_overtime(
    hours_before: str, hours: str, expected: str
) -> None:
    """The 20% starts after the 48th hour of the week, not the 8th."""
    rules = load_ccnl("ooss-unsic-confsal").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(hours),
        Decimal(10),
        weekly_hours_before=Decimal(hours_before),
    )
    rate = resolve_overtime_rate(
        event, CCNLOvertimeBands(rules.time_supplements.overtime_bands)
    )
    assert Decimal(hours) * Decimal(10) * rate.multiplier == Decimal(expected)
