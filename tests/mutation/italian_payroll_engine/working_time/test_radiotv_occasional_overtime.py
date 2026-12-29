"""Radiotelevisive art. 44: occasional overtime has its own band past the first hour.

Up to 48 hours a week 33% by day; occasional overtime 34% after the first
hour of the day (``OvertimeEvent.non_occasional`` false); past 48 hours a
week 34% for everyone.  Three hours at EUR 10: 3 x 13.30 = 39.90, occasional
13.30 + 2 x 13.40 = 40.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

_RULES = load_ccnl("radiotelevisive-televisivo").work_rules
assert _RULES is not None
assert _RULES.time_supplements is not None
_BANDS = CCNLOvertimeBands(_RULES.time_supplements.overtime_bands)


@pytest.mark.parametrize(
    ("non_occasional", "pay"),
    [(True, "39.90"), (False, "40.10")],
)
def test_the_occasional_band_holds_only_for_occasional_overtime(
    non_occasional: bool, pay: str
) -> None:
    """33% first; the weekly tier stays reported without the hours of the week."""
    event = OvertimeEvent(
        date(2026, 6, 10), Decimal(3), Decimal(10), non_occasional=non_occasional
    )
    rate = resolve_overtime_rate(event, _BANDS)
    assert (Decimal(30) * rate.multiplier).quantize(Decimal("0.01")) == Decimal(pay)
    assert [band.code for band, _ in rate.tiers] == ["OT_DIURNO_OLTRE_48"]
