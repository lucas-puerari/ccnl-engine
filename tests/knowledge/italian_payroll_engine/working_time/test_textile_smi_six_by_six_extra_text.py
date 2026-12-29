"""SMI art. 36, signed 2022 PDF p. 57: hours 37-40 of a 6x6 shift.

At level 3 (EUR 1,853.17 in March 2026), each supplementary hour
is 1,853.17 / 156 = EUR 11.88; four hours are EUR 47.52.
Hours 41-45 earn 35% and hours past 45 earn 45%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent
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
        roles=frozenset({"six_by_six"}) if six_by_six else frozenset(),
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=6,
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


@pytest.mark.parametrize(
    ("six_by_six", "before", "hours", "expected"),
    [
        (True, "36", "4", "47.52"),
        (True, "40", "1", "16.04"),
        (True, "45", "1", "17.22"),
        (False, "36", "4", "64.15"),
    ],
    ids=["supplementary", "first-overtime", "later-overtime", "other-schedule"],
)
def test_the_six_day_shift_has_ordinary_supplementary_hours(
    six_by_six: bool, before: str, hours: str, expected: str
) -> None:
    """The signed 156 divisor applies through hour 40, without an OT premium."""
    result = regular_period(
        employment=_worker(six_by_six),
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10),
                Decimal(hours),
                weekly_hours_before=Decimal(before),
            ),
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal(expected)
