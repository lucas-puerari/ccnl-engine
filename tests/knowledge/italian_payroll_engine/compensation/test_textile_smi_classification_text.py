"""SMI classification, signed 2022 PDF pp. 117, 119.

The assistant is equated to an impiegato at level 5 although still an
intermediate. Traditional cutters reach level 4 after 18 months at level 3.
In March 2026 the level 3, 4 and 5 bases are EUR 1853.17, 1938.95,
and 2037.96 respectively. The cutter increase is EUR 85.78 a month;
the assistant's level 5 pay is EUR 99.01 above level 4.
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


def _base(level: str, role: str, started: date | None = None) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code=level,
            roles=frozenset({role}),
            level_started_on=started,
            category=WorkerCategory.OPERAIO if level == "3" else None,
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


def test_cutter_after_eighteen_months() -> None:
    """The level 3 cutter starts in September 2024 and reaches 4 in March 2026."""
    assert _base("3", "traditional_cutter", date(2024, 9, 1)) == Decimal("1938.95")
    assert _base("3", "traditional_cutter", date(2024, 10, 1)) == Decimal("1853.17")


def test_assistant_earns_level_five() -> None:
    """The assistant's base equals the clerical level 5 base, not level 4."""
    assert _base("4", "textile_assistant") == Decimal("2037.96")
