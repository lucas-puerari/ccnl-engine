"""An employer rate chosen without the worker category is provisional."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.rate.rules import (
    CATEGORY_RATE_ASSUMED_CODE,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _run(category: WorkerCategory | None = None) -> list[str]:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-artigianato",
        level_code="5",
        employer=EmployerProfile(headcount=Headcount(10)),
        opening_state=PeriodState.zero(),
        category=category,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    return [i.code for i in result.issues if i.status is CalculationStatus.PROVISIONAL]


def test_run_without_category_is_provisional() -> None:
    """The run carries the issue until the category is declared."""
    assert CATEGORY_RATE_ASSUMED_CODE in _run()
    assert CATEGORY_RATE_ASSUMED_CODE not in _run(WorkerCategory.OPERAIO)
