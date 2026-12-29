"""2013 art. 80 p. 59: unanswered union overtime data request.

The caller knows whether the firm failed to comply for thirty days; the
existing OvertimeEvent multiplier states the resulting 50% in place of the
usual 30%. Level 4 April 2026: 1,468.88 / 173 * 2 * 1.50 = EUR 25.47,
compared with EUR 22.08 ordinarily (difference EUR 3.39).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_union_data_noncompliance_replaces_the_overtime_premium() -> None:
    """The caller states the established failure through multiplier=1.50."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 4, 8),
            Decimal(2),
            multiplier=Decimal("1.50"),
            kind=OvertimeKind.WEEKDAY,
        ),
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        month=4,
    )
    assert amounts(result, "2026-04-regular_evt0") == [Decimal("25.47")]
