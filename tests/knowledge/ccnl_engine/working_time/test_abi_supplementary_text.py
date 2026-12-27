"""Signed coordinated ABI art. 38 c. 16, pp. 99-100: part-time extra hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.inputs import WeeklyHours
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.ccnl_engine.compensation.test_abi_tables_and_hours_text import _run

pytestmark = pytest.mark.census("bancari-abi")


def test_two_supplementary_hours_use_the_full_time_hourly_rate() -> None:
    """Art. 38 c. 16: 2,742.34 / 204.92 * 2 = EUR 26.76, no premium."""
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY),
        weekly_hours=WeeklyHours(Decimal("18.5")),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("26.76")
