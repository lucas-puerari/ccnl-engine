"""Signed base Art. 32, PDF pp. 60-61: interruption and recovery.

Only a group 3 worker retains pay for a short force-majeure interruption;
all groups retain pay for hours kept at the plant after a longer interruption.
Recovered hours within 30 days are at normal rate, not overtime premium.
At level I the January 2026 minimum is EUR 1,614.73: one recovered hour
costs 1,614.73 / 173 = EUR 9.33 (Art. 18, PDF p. 45).
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_short_interruption_is_only_paid_for_group_three() -> None:
    """The group qualifier is not repeated in the long-presence rule."""
    path = (
        Path(__file__).resolve().parents[4]
        / "src/italian_payroll_engine/knowledge/census"
        / "gomma-plastica-federazione-gomma-plastica.json"
    )
    rows = json.loads(path.read_text())["requirements"]
    text = next(row for row in rows if row["id"] == "base_salary_work_interruption")[
        "remediation"
    ]
    assert "Per i lavoratori di cui al Gruppo 3" in text
    assert "Gruppi 1-2 are not automatically paid" in text
    assert "all groups receive pay for every hour present" in text
    assert "EUR 9.33" in text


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
