"""Hourly deductions for a partly worked chemical-industry month."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.services import run_proration
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_chemical_hire_deducts_unworked_hours() -> None:
    """Chimica art. 16 point 1 b: deduct hours not worked at 1/175.

    Hired 16 March 2026: 10 weekdays missed at 8 hours each, so a
    1,750 EUR monthly wage retains (175 - 80) / 175 = 950 EUR.
    """
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=EmploymentPeriod(started_on=date(2026, 3, 16)),
            period_id=SimpleNamespace(year=2026, month=3),
            opening_state=SimpleNamespace(accrual=SimpleNamespace(competence_runs=())),
            weekly_rest_day=Weekday.SUNDAY,
            roles=None,
            level_code="1",
            work_pattern=None,
            employer=EmployerProfile(headcount=Headcount(50)),
            weekly_hours=None,
            full_time_weekly_hours=None,
            full_time_week_days=None,
            rota=None,
            service_percentage_pay=None,
            home_work=None,
        ),
    )
    result = run_proration(
        request, load_ccnl("chimica-farmaceutica-federchimica"), RunKind.REGULAR
    )
    chain = MonthlyPayChain(base=Decimal(1750), seniority=Decimal(0), allowances=())

    assert result.inputs()["hours_deducted"] == Decimal(80)
    assert result.apply(chain).base == Decimal(950)
