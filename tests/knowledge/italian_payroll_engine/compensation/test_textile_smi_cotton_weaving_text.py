"""Cotton weaving, signed 2022 PDF pp. 135 and 137; 2024 renewal p. 37.

Machine weaving is level 2 for the first 18 months, level 3 after 18
months at level 2. In March 2026 the national monthly ERN is EUR 1,760.02
at level 2 and EUR 1,853.17 at level 3, a EUR 93.15 increase.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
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


def _base(started: date) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code="2",
            roles=frozenset({"cotton_weaving_machine"}),
            level_started_on=started,
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2023, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, BaseSalaryEarning)
        ),
        Decimal(0),
    )


def test_cotton_weaving_after_eighteen_months() -> None:
    """September 2024 plus 18 full months reaches level 3 in March 2026."""
    assert _base(date(2024, 9, 1)) == Decimal("1853.17")


def test_cotton_weaving_before_eighteen_months() -> None:
    """October 2024 has only 17 full months in March 2026; level 2 remains."""
    assert _base(date(2024, 10, 1)) == Decimal("1760.02")
