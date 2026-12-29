"""SMI art. 56, signed 2022 PDF pp. 74-75: parental leave.

The contractual divisors are 173 hours for a 40-hour week and 156 for a
six-by-six shift. At level 3 in March 2026 eight hours (two four-hour
groups) cost 8 x EUR 1,853.17 / 173 = EUR 85.70; three groups on a 6x6
schedule, twelve hours, cost 12 x EUR 1,853.17 / 156 = EUR 142.55.
A month of parental leave accrues no ferie or extra-month pay (art. 56,
p. 75); the text keeps only TFR. Six months use 1,038 or 936 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(six_by_six: bool) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset(),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        full_time_weekly_hours=WeeklyHours(Decimal(36 if six_by_six else 40)),
        full_time_week_days=6 if six_by_six else 5,
    )


@pytest.mark.parametrize(
    ("six_by_six", "daily_hours", "hours", "deducted"),
    [(False, "8", "8", "85.70"), (True, "6", "12", "142.55")],
    ids=["forty-hour-week", "six-by-six"],
)
def test_parental_leave_hour_uses_its_contractual_divisor(
    six_by_six: bool, daily_hours: str, hours: str, deducted: str
) -> None:
    """Each group uses 173 or 156 and the leave totals whole days."""
    groups = int(hours) // 4
    event = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, 10 + n), Decimal(4)) for n in range(groups)),
        date(2025, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(daily_hours),
    )
    result = regular_period(
        employment=_worker(six_by_six), year=2026, month=3, events=(event,)
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0_abs" in i.item_id),
        Decimal(0),
    ) == Decimal(deducted)
