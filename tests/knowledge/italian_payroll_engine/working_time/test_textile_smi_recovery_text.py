"""SMI art. 57, signed 2022 PDF p. 75: recovered hours at normal rate.

One hour recovered by agreement in March 2026 at level 3 earns
EUR 1,853.17 / 173 = EUR 10.71, with no overtime supplement.
The caller attests the sixty-day window and the company/RSU agreement.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_an_hour_recovered_at_normal_rate() -> None:
    """The art. 57 recovery has a multiplier of one, unlike overtime."""
    recovered = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(1), multiplier=Decimal(1)),),
    )
    assert [
        decision.amount
        for decision in recovered.decisions
        if decision.capability == "overtime"
        and decision.rule == "request:events[0].OvertimeEvent"
    ] == [Decimal("10.71")]
