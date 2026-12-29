"""SMI arts. 34-35, signed 2022 PDF pp. 53 and 55.

March 2026 level 3 earns EUR 1,853.17 / 173 hourly. Four hours at
12% and four at 15% add EUR 11.57; eight urgent hours at 21% add
EUR 18.00. The same contractual monthly wage is paid during recovery.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _premium(kind: OvertimeKind, before: int) -> Decimal:
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(8),
        kind=kind,
        yearly_overtime_hours_before=Decimal(before),
    )
    ordinary = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    actual = regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(event,)
    )
    return actual.period_gross - ordinary.period_gross


def test_the_first_48_hours_and_the_next_hours() -> None:
    """The threshold divides one programme event into two premiums."""
    assert _premium(OvertimeKind.MULTIWEEK, 44) == Decimal("11.57")
    assert _premium(OvertimeKind.MULTIWEEK, 0) == Decimal("10.28")


def test_urgent_flexibility_pays_the_premium_alone() -> None:
    """Urgency has its own 21% tier rather than ordinary overtime."""
    assert _premium(OvertimeKind.MULTIWEEK_SUDDEN, 0) == Decimal("18.00")
