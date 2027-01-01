"""Unionchimica art. 17, chimica-concia: the weekly tiers of the overtime.

At EUR 10 an hour, the hour paid with its maggiorazione:

- April 2026, 3 hours from 37.5: 1 hour at 0% to 38.5, 2 at 10%: 10 + 22 = 32;
  from 1 May 2026 all at 10%: 33;
- 4 weekday hours from 46: 2 at 10%, 2 at 30%: 22 + 26 = 48;
- 3 night hours from 47: 50%, 60% (the 49th), 75%: 15 + 16 + 17.50 = 48.50;
- 2 holiday hours from 47: 50%, then 70%: 15 + 17 = 32.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("day", "kind", "before", "hours", "expected"),
    [
        (date(2026, 4, 14), OvertimeKind.WEEKDAY, "37.5", "3", "32.00"),
        (date(2026, 5, 12), OvertimeKind.WEEKDAY, "37.5", "3", "33.00"),
        (date(2026, 5, 12), OvertimeKind.WEEKDAY, "46", "4", "48.00"),
        (date(2026, 5, 12), OvertimeKind.NIGHT, "47", "3", "48.50"),
        (date(2026, 5, 12), OvertimeKind.HOLIDAY, "47", "2", "32.00"),
    ],
    ids=["april", "may", "past-48", "night", "holiday"],
)
def test_the_weekly_tiers(
    day: date, kind: OvertimeKind, before: str, hours: str, expected: str
) -> None:
    """One rate an hour, the larger absorbing the smaller."""
    rules = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    event = OvertimeEvent(
        day,
        Decimal(hours),
        Decimal(10),
        kind=kind,
        weekly_hours_before=Decimal(before),
    )
    rate = resolve_overtime_rate(
        event, CCNLOvertimeBands(rules.time_supplements.overtime_bands)
    )
    paid = Decimal(hours) * Decimal(10) * rate.multiplier
    assert paid.quantize(Decimal("0.01")) == Decimal(expected)
