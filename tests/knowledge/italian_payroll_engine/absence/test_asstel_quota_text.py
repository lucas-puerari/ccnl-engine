"""Asstel coordinated text, p. 103, Art. 40 cc. 2-3."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


def test_hourly_deduction() -> None:
    """One ordinary hour at €1,988.73 / 173 costs €11.50."""
    result = regular_period(
        ccnl_id="telecomunicazioni-asstel",
        level_code="C1",
        year=2026,
        month=7,
        events=(AbsenceEvent(date(2026, 7, 7), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("11.50")
