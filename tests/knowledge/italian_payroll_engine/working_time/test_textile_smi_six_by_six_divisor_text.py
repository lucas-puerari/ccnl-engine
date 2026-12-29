"""SMI arts. 45 and 56, signed 2022 PDF pp. 67 and 74.

Six six-hour days are 36 full-time hours and the signed fixed hourly
coefficient for hours through the fortieth is 156, not the 173 of 40h.
At level 3 in March 2026 a six-hour rotating night shift adds
6 x EUR 1,853.17 / 156 x 38% = EUR 27.08 rather than EUR 24.42.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_a_six_by_six_hour_uses_156_not_173() -> None:
    """The caller states a full-time 36h week on six days."""
    hired = date(2026, 1, 1)
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(hired, None),
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=6,
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(6), kind=ShiftKind.NIGHT),
        ),
    )
    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal("27.08")
    ]
