"""Grafici editoriali: overtime at 35%, and at 60% on a Sunday, a holiday, at night.

CCNL 2024-2026, PDF p. 102 (operai) and 114 (impiegati): "lavoro straordinario
feriale: 35%; lavoro notturno: 60%; lavoro festivo: 60% [...] Le suddette
percentuali non sono cumulabili"; "È considerato lavoro festivo quello eseguito
la domenica", but for the guardiani, custodi and portieri.

March 2026: operaio of level C1, 1,954.44 / 173 = 11.2973 an hour, 45.1894 for
four hours; impiegato of level B2, 2,196.05 / 170 = 12.9179, 51.6718.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.tier.policies import TIER_EXCEPTION

pytestmark = pytest.mark.census("grafica-editoria-aieg")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _result(level: str, category: WorkerCategory, kind: OvertimeKind) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="grafica-editoria-aieg",
            level_code=level,
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(_DAY, Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(level: str, category: WorkerCategory, kind: OvertimeKind) -> Decimal:
    items = [
        i.amount
        for i in _result(level, category, kind).pay_items
        if "_evt0" in i.item_id
    ]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("level", "category", "kind", "pay"),
    [
        ("C1", WorkerCategory.OPERAIO, _K.WEEKDAY, "61.01"),
        ("C1", WorkerCategory.OPERAIO, _K.SUNDAY, "72.30"),
        ("C1", WorkerCategory.OPERAIO, _K.HOLIDAY, "72.30"),
        ("C1", WorkerCategory.OPERAIO, _K.NIGHT, "72.30"),
        ("C1", WorkerCategory.OPERAIO, _K.NIGHT_HOLIDAY, "72.30"),
        ("B2", WorkerCategory.IMPIEGATO, _K.WEEKDAY, "69.76"),
        ("B2", WorkerCategory.IMPIEGATO, _K.SUNDAY, "82.67"),
        ("B2", WorkerCategory.IMPIEGATO, _K.HOLIDAY, "82.67"),
        ("B2", WorkerCategory.IMPIEGATO, _K.NIGHT, "82.67"),
        ("B2", WorkerCategory.IMPIEGATO, _K.NIGHT_HOLIDAY, "82.67"),
    ],
    ids=[
        "operaio-weekday",
        "operaio-sunday",
        "operaio-holiday",
        "operaio-night",
        "operaio-night-holiday",
        "impiegato-weekday",
        "impiegato-sunday",
        "impiegato-holiday",
        "impiegato-night",
        "impiegato-night-holiday",
    ],
)
def test_overtime_by_kind_of_day(
    level: str, category: WorkerCategory, kind: OvertimeKind, pay: str
) -> None:
    """Four hours: 35%, or 60% alone."""
    assert _paid(level, category, kind) == Decimal(pay)


def test_the_sunday_of_a_guardiano_is_a_notice() -> None:
    """Guardiani, custodi and portieri take 35% on a Sunday."""
    result = _result("C1", WorkerCategory.OPERAIO, _K.SUNDAY)
    notices = [i for i in result.issues if i.code == TIER_EXCEPTION]
    assert [i.blocks for i in notices] == [False]
    assert "guardiano, custode or portiere" in notices[0].message
