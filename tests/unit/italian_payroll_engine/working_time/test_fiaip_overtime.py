"""FIAIP art. 109: overtime at 15% on the hourly quota (1/168, art. 161).

Level IV, January 2026, 1,782.68 a month: 10 hours of weekday overtime pay
10 x 1,782.68 / 168 x 1.15 = 122.03.  Art. 106: a flexible week earns 45
minutes up to 44 hours and 70 up to 48.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL_ID = "agenti-immobiliari-fiaip"


@pytest.mark.census("agenti-immobiliari-fiaip")
def test_the_flexible_week_earns_45_or_70_minutes() -> None:
    """44 hours: three quarters of an hour; 48 hours: 70 minutes."""
    work = load_ccnl(_CCNL_ID).work_rules
    assert work is not None
    assert work.leave_rules is not None
    flex = work.leave_rules.flexibility
    assert flex is not None
    assert flex.hours_for(Decimal(44)) == Decimal("0.75")
    assert flex.hours_for(Decimal(48)) == Decimal(70) / 60
