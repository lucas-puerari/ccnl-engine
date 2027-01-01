"""Art. 83 weekly overtime tiers on a hand-computed sport-facilities week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import ContributableHours, Permanent, WeeklyHours
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("impianti-sportivi-sport")


def test_week_crossing_48_hours() -> None:
    """After 40h, 8h x EUR 10 x 1.15 + 2h x EUR 10 x 1.20 = EUR 116."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impianti-sportivi-sport",
                level_code="VI",
                seniority=new_hire(),
                weekly_hours=WeeklyHours(Decimal(40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(160)),
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(10),
                        Decimal(10),
                        weekly_hours_before=Decimal(40),
                    ),
                ),
            ),
        )
    )
    assert sum(
        (item.amount for item in result.pay_items if item.kind == "overtime_earning"),
        Decimal(0),
    ) == Decimal(116)
    assert "overtime_tier_not_applied" not in {issue.code for issue in result.issues}
