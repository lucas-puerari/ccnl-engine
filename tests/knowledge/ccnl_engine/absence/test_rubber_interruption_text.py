"""Signed base Art. 32, PDF pp. 60-61: interruption and recovery.

A group 3 worker retains ordinary pay for a force-majeure interruption of at
most 60 minutes and for all hours kept in the plant if it lasts longer.
Recovered hours within 30 days are at normal rate, not overtime premium.
At level I the January 2026 minimum is EUR 1,614.73: one recovered hour
costs 1,614.73 / 173 = EUR 9.33 (Art. 18, PDF p. 45).
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_a_worker_kept_at_the_plant_retains_whole_pay() -> None:
    """The paid interruption is not an unpaid absence event."""
    normal = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        year=2026,
        month=1,
    )
    assert normal.period_gross == Decimal("1644.73")
    assert not [d for d in normal.decisions if d.capability == "absence"]


def test_recovered_force_majeure_hour_is_at_normal_rate() -> None:
    """The caller states the recovered hour, not a premium or unpaid absence."""
    recovered = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        year=2026,
        month=1,
        events=(OvertimeEvent(date(2026, 1, 7), Decimal(1), multiplier=Decimal(1)),),
    )
    (decision,) = (
        d
        for d in recovered.decisions
        if d.capability == "overtime" and d.rule == "request:events[0].OvertimeEvent"
    )
    assert decision.amount == Decimal("9.33")
