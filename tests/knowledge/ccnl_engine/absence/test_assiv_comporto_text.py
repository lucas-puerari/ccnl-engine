"""2013 arts. 124-125, pp. 83-84: 180 paid days, 240 retained days.

A different illness on the 240th day of the calendar year still keeps
employment; the 241st does not. The 181st day has no employer top-up.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_ordinary_comporto_outlasts_the_paid_period() -> None:
    """The signed 240 calendar-year days are distinct from the 180 paid days."""
    work = load_ccnl("vigilanza-privata-assiv").work_rules
    assert work is not None
    sick = work.sickness_rules
    assert sick is not None
    assert sick.comporto_calendar_year
    assert sick.max_duration_days == 240
    assert [(t.month_from, t.integration_rate) for t in sick.tiers] == [
        (7, Decimal(0))
    ]
