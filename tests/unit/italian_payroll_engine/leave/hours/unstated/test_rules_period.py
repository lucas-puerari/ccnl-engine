"""Days of a part-time worker whose accrual hours no balance says."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.hours.unstated.rules import hours_notice
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_the_days_paid_are_named_by_bucket_and_year() -> None:
    """A settled balance with no ratio: a notice that does not block."""
    request = SimpleNamespace(
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        month_segments=(),
        opening_state=SimpleNamespace(accrual=SimpleNamespace(extra_month_windows=())),
    )
    held = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(24), Decimal(0))
    paid = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(24), Decimal(0), settled=True)

    (issue,) = hours_notice(
        cast("PeriodCalculationRequest", request),
        LeaveAccount((held,)),
        LeaveAccount((paid,)),
        period_hours=True,
    )

    assert issue.message == (
        "the balance of ferie 2025 does not say at which hours its days matured: "
        "they are worth the pay in force; state LeaveBalance.hours_twelfths if "
        "the hours were others"
    )
    assert (issue.capability, issue.blocks) == ("leave", False)
