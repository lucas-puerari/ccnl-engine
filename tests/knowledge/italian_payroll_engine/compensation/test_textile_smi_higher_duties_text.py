"""SMI art. 51, signed 2022 PDF pp. 69-70: higher duties pay.

Level 3 in March 2026 earns EUR 1,853.17; level 4 earns EUR 1,938.95.
Of 22 working weekdays, six precede the assignment, nine fall in it,
and seven follow: 505.41 + 793.21 + 589.65 = EUR 1,888.27.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.models import BaseSalaryEarning
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("tessile-smi")


def test_higher_duties_pay_the_difference_for_nine_workdays() -> None:
    """Technical need triggers the higher-duties pay gap.

    2022 pp. 69-70: temporary higher duties require comprovate esigenze
    di ordine tecnico. The gap includes collective company elements;
    with none stated, level 4 minus level 3 ERN = 1938.95 - 1853.17
    = 85.78 monthly, from the first assigned day.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "3"),
                MonthSegment(date(2026, 3, 10), "4"),
                MonthSegment(date(2026, 3, 21), "3"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [
        item.amount for item in result.pay_items if isinstance(item, BaseSalaryEarning)
    ] == [Decimal("1888.27")]
