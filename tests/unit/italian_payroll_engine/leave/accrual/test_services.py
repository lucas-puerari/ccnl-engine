"""The distinction between vertical part time and a compressed full-time week."""

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.leave.accrual.services import vertical_week_ratio
from italian_payroll_engine.leave.models import LeaveRules

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


@pytest.mark.parametrize(
    ("leave_week", "weekly", "full_time", "expected"),
    [
        (5, 37, 37, None),
        (5, 36, 37, Decimal("0.8")),
        (None, 37, 37, Decimal("0.8")),
        (5, None, 37, Decimal("0.8")),
        (5, 37, None, Decimal("0.8")),
    ],
)
def test_only_part_time_prorates_a_fixed_leave_week(
    leave_week: int | None,
    weekly: int | None,
    full_time: int | None,
    expected: Decimal | None,
) -> None:
    """Only a fixed week with confirmed full-time hours skips the ratio."""
    daily = Decimal(weekly or 32) / 4
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
            full_time_weekly_hours=(
                None if full_time is None else WeeklyHours(Decimal(full_time))
            ),
            full_time_week_days=5,
            work_pattern=WorkPattern(weekday_hours=(*(daily,) * 4, *(Decimal(0),) * 3)),
        ),
    )
    rules = LeaveRules(default_annual_days=Decimal(20), ferie_week_days=leave_week)
    assert vertical_week_ratio(request, rules) == expected
