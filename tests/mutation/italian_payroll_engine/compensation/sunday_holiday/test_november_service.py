"""The November quota follows service on the fourth, not a full year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("agreement", "level", "quota"),
    [
        ("edilizia-ance-impiegati", "3", "79.28"),
        ("edilizia-artigianato-cna", "5", "87.17"),
        ("edilizia-cooperative-ancpl", "5", "90.85"),
        ("edilizia-pmi-confapi-aniem", "5", "86.66"),
        ("funivie-anef", "4", "77.78"),  # 2,022.32 / 26
    ],
)
@pytest.mark.parametrize(
    ("start", "end", "owed"),
    [
        (date(2026, 11, 10), None, False),
        (date(2025, 1, 1), date(2026, 11, 3), False),
        (date(2026, 11, 4), None, True),
        (date(2025, 1, 1), date(2026, 11, 4), True),
    ],
)
def test_service_on_four_november(
    agreement: str, level: str, quota: str, start: date, end: date | None, owed: bool
) -> None:
    """The start and end dates are inclusive, and the quota is never prorated."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            ccnl_id=agreement,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 27),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(start, end),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    amounts = [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("ex_november_fourth_")
    ]
    assert amounts == ([Decimal(quota)] if owed else [])
    assert "ex_november_fourth_full_quota" not in {
        issue.code for issue in result.issues
    }
