"""Signed ABI art. 38 c. 2(a), PDF p. 93: vertical part-time ferie."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_three_day_week_matures_twelve_not_twenty_ferie_days() -> None:
    """Art. 38 p. 93: 20 x 3/5 = 12 days/year, or one day in March.

    Art. 38 c. 12 p. 97 proportions pay only once. The day count already
    includes 3/5, so one full day pays 13 x 2,742.34 / 360 = EUR 99.03
    at 3A1, not EUR 59.42 (which applied 3/5 again).
    A horizontal 22.2-hour week retains 20 days and pays EUR 99.03
    times 20/12 times 3/5 = EUR 99.03 for March.
    """
    period = EmploymentPeriod(
        date(2026, 3, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
    )
    day = Decimal("7.4")
    vertical = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=period,
        weekly_hours=WeeklyHours(Decimal("22.2")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
        work_pattern=WorkPattern(weekday_hours=(day, day, day, *(Decimal(0),) * 4)),
    )
    horizontal = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=period,
        weekly_hours=WeeklyHours(Decimal("22.2")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
        work_pattern=WorkPattern(
            weekday_hours=(*(Decimal("4.44"),) * 5, Decimal(0), Decimal(0))
        ),
    )
    assert amounts(vertical, "leave_ferie") == [Decimal("99.03")]
    assert amounts(horizontal, "leave_ferie") == [Decimal("99.03")]
