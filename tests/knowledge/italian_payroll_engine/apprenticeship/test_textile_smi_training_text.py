"""SMI art. 31 A, signed 2022 PDF p. 45: first-level training hours.

Level 3 is EUR 1853.17 in March 2026. With 60 school hours unpaid,
20 hours at the employer at 10%, and 80 work hours at 60% in the first
year, the month pays (80 x .60 + 20 x .10) / 160 x 1853.17 = EUR 579.12.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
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


def test_employer_training_is_ten_percent_of_destination_pay() -> None:
    """The training share is of qualified pay, not of the reduced work pay."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            contract_type=Apprentice(
                0,
                track="qualifica_diploma_hours",
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
                hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
                programme_months=36,
            ),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 3, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [
        item.amount for item in result.pay_items if isinstance(item, BaseSalaryEarning)
    ] == [Decimal("579.12")]
