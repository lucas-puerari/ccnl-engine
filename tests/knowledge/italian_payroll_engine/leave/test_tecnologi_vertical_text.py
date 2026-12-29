"""University technologists' part-time annual leave in the working week."""

from datetime import date
from decimal import Decimal
from typing import TypedDict

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkPattern
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


class _Options(TypedDict):
    ccnl_id: str
    level_code: str
    employment_period: EmploymentPeriod
    weekly_hours: WeeklyHours
    full_time_weekly_hours: WeeklyHours


def test_vertical_week_prorates_leave_days() -> None:
    """2024 art. 109(9) pp. 131-132: 3 working days out of 5.

    2024 art. 95(5) p. 111: 28 days on a five-day week after 3 years.
    28 / 12 = 2.3333 days, and 28 / 12 x 3/5 = 1.4 days.
    """
    options: _Options = {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "employment_period": EmploymentPeriod(date(2020, 1, 1)),
        "weekly_hours": WeeklyHours(Decimal(24)),
        "full_time_weekly_hours": WeeklyHours(Decimal(36)),
    }
    vertical = commercio_run(
        work_pattern=WorkPattern(
            weekday_hours=(Decimal(8), Decimal(8), Decimal(8), *(Decimal(0),) * 4)
        ),
        **options,
    )
    horizontal = commercio_run(
        work_pattern=WorkPattern(
            weekday_hours=(*(Decimal("4.8"),) * 5, Decimal(0), Decimal(0))
        ),
        **options,
    )
    assert vertical.closing_state.accrual.leave.balance(
        LeaveBucket.FERIE, 2026
    ).accrued == Decimal("1.4")
    assert horizontal.closing_state.accrual.leave.balance(
        LeaveBucket.FERIE, 2026
    ).accrued == Decimal("2.333333333333333333333333333")
