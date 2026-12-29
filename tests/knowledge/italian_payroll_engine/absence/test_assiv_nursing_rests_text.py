"""2023 replacement p. 42: nursing rests are advanced at full pay by the firm.

Five days of two hours at GPG level 4, April 2026: 10 * 1,468.88 / 173
= EUR 84.91 deducted from wages and EUR 84.91 advanced for INPS.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveHours, NursingRestEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_first_year_daily_rests_are_advanced_at_whole_pay() -> None:
    """The two-hour rest is not a reduction in monthly gross pay."""
    rest = NursingRestEvent(
        tuple(LeaveHours(date(2026, 4, d), Decimal(2)) for d in (6, 7, 8, 9, 10)),
        date(2026, 1, 1),
    )
    result = commercio_run(
        rest,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    (decision,) = (d for d in result.decisions if d.capability == "nursing_rests")
    assert decision.inputs["deduction"] == Decimal("84.91")
    assert decision.inputs["indemnity"] == Decimal("84.91")
    assert decision.inputs["integration"] == Decimal(0)
    assert result.period_gross == Decimal("1553.79")  # base plus INPS advance


def test_a_four_hour_shift_has_only_one_paid_nursing_rest_hour() -> None:
    """2023 p. 42: under six daily hours there is one rest, not two.

    At half time, the monthly minimum is EUR 734.44; an hour is
    EUR 1,468.88 / 173 = EUR 8.49, both deducted and advanced by INPS.
    """
    result = commercio_run(
        NursingRestEvent(
            (LeaveHours(date(2026, 4, 6), Decimal(1)),),
            date(2026, 1, 1),
        ),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    (decision,) = (d for d in result.decisions if d.capability == "nursing_rests")
    assert decision.inputs["deduction"] == Decimal("8.49")
    assert decision.inputs["indemnity"] == Decimal("8.49")
