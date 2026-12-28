"""Signed ABI art. 44(2), coordinated PDF p. 116: EUR 30.68 per 24 hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from ccnl_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from tests.knowledge.ccnl_engine.compensation.test_abi_tables_and_hours_text import _run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_full_day_of_availability_has_its_own_pay() -> None:
    """Art. 44(2), p. 116: EUR 30.68 for a full 24-hour standby."""
    ordinary = _run("3A1", PayrollRun.regular(2026, 3))
    standby = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(24)),
    )
    assert standby.period_gross - ordinary.period_gross == Decimal("30.68")
