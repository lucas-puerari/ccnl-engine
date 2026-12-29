"""Hourly parental leave in the signed 2023 replacement, PDF p. 41."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_two_half_days_of_parental_leave() -> None:
    """2023 p. 41: half of eight hours, not less than four, on each day.

    April 2026 level 4, monthly EUR 1,468.88; eight hours / 173
    deduct EUR 67.93. INPS pays its statutory indemnity separately.
    """
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 4, 7), Decimal(4)),
            LeaveHours(date(2026, 4, 8), Decimal(4)),
        ),
        date(2024, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal("1468.88"), Decimal(0)),
    )
    result = commercio_run(
        leave,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal("67.93")
    # A full day of leave: 1,468.88 x 14 / 12 / 30 x 80% = 45.70.
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0_inps")
    ] == [Decimal("45.70")]
