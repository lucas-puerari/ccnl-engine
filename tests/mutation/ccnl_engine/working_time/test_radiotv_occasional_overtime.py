"""Radiotelevisive art. 44: occasional overtime has its own band past the first hour.

Up to 48 hours a week 33% by day; occasional overtime 34% after the first
hour of the day (``OvertimeEvent.non_occasional`` false); past 48 hours a
week 34% for everyone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import OvertimeEvent
from ccnl_engine.working_time.overtime.models import CCNLOvertimeBands
from ccnl_engine.working_time.overtime.policies import resolve_overtime_rate

_RULES = load_ccnl("radiotelevisive-televisivo").work_rules
assert _RULES is not None
assert _RULES.time_supplements is not None
_BANDS = CCNLOvertimeBands(_RULES.time_supplements.overtime_bands)


@pytest.mark.parametrize(
    ("non_occasional", "tiers"),
    [
        (True, ["OT_DIURNO_OLTRE_48"]),
        (False, ["OT_DIURNO_OLTRE_48", "OT_DIURNO_OCCASIONALE"]),
    ],
)
def test_the_occasional_band_holds_only_for_occasional_overtime(
    non_occasional: bool, tiers: list[str]
) -> None:
    """33% first; the tiers of the event include the occasional one only if so."""
    event = OvertimeEvent(
        date(2026, 6, 10), Decimal(3), Decimal(10), non_occasional=non_occasional
    )
    rate = resolve_overtime_rate(event, _BANDS)
    assert rate.multiplier == Decimal("1.33")
    assert [band.code for band, _ in rate.tiers] == tiers
