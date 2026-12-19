"""Unionchimica art. 24, Chimica - Concia e Settori accorpati (CCNL 2009 p. 160).

"La retribuzione oraria si ottiene dividendo la retribuzione mensile per
175. La retribuzione giornaliera si ottiene dividendo la retribuzione
mensile per 25."
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CCNL = load_ccnl("chimica-affini-pmi-unionchimica")


def test_the_daily_pay_is_a_twenty_fifth() -> None:
    """The monthly pay over 25."""
    work = _CCNL.work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method is DailyDivisorMethod.BY_25


def test_the_hourly_pay_is_a_hundred_and_seventy_fifth() -> None:
    """The monthly pay over 175."""
    assert _CCNL.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == Decimal(175)
