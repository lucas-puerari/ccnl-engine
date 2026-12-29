"""2014 Art. 26, PDF p. 30: pay the grade of temporary higher duties.

Wood D is 1,639.71 and C is 1,734.61 in March 2026 (signed table
p. 4). From the 10th to 20th March there are ten higher-grade working
days of the 26-day commercial month: D * 16/26 + C * 10/26 = 1,676.21.
"""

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

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_higher_duties_for_ten_working_days() -> None:
    """The worker keeps level D but receives level C pay during the assignment."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "D"),
                MonthSegment(date(2026, 3, 10), "C"),
                MonthSegment(date(2026, 3, 21), "D"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [i.amount for i in result.pay_items if isinstance(i, BaseSalaryEarning)] == [
        Decimal("1676.21")
    ]
