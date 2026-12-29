"""Signed ABI art. 38 c. 2, pp. 93-94: part-time leave and full service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_half_time_leaver_receives_leave_at_the_current_half_time_rate() -> None:
    """Art. 38 p. 93: 20/12 * (13 * 2742.34 / 360) / 2 = EUR 82.52."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
    )
    assert amounts(result, "leave_ferie") == [Decimal("82.52")]
