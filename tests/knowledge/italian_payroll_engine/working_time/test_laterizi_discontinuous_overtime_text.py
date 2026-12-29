"""Laterizi art. 68 (CCNL 12 February 2020, PDF pp. 70-71): discontinuous overtime.

"Le ore prestate oltre le 50 e fino alle 60 settimanali sono retribuite con
la maggiorazione del 27%. Le ore prestate oltre le 60 settimanali sono
retribuite con la maggiorazione del 30%", in place of the 27% to 48 hours
and the 30% beyond of art. 67 (p. 70).  The majorations are on minimo and
contingenza (art. 67, last paragraph).

Operaio C, March 2026: the hourly quota of minimo and contingenza is 11.504
for the continuous operaio (over 174) and for the discontinuous of a 50-hour
week (the pay times 50/40, over 217.5).  Two weekday overtime hours:

- discontinuous, after 50 hours: 2 x 11.504 x 1.27 = 29.22;
- discontinuous, after 59: 11.504 x (1.27 + 1.30) = 29.57;
- discontinuous, after 60: 2 x 11.504 x 1.30 = 29.91;
- continuous, after 50: the 30% beyond 48 of art. 67, 29.91.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("laterizi-industria-f021")

_HIRED = date(2025, 1, 1)


def _overtime(week: int | None, before: int) -> Decimal:
    event = OvertimeEvent(
        date(2026, 3, 12),
        Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(before),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="laterizi-industria-f021",
                level_code="C",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                full_time_weekly_hours=None
                if week is None
                else WeeklyHours(Decimal(week)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (earning,) = [i for i in result.pay_items if type(i).__name__ == "OvertimeEarning"]
    return earning.amount


@pytest.mark.parametrize(
    ("week", "before", "paid"),
    [
        (50, 50, "29.22"),
        (50, 59, "29.57"),
        (50, 60, "29.91"),
        (None, 50, "29.91"),
    ],
    ids=[
        "discontinuous-27",
        "straddling-60",
        "discontinuous-30",
        "continuous-30",
    ],
)
def test_the_discontinuous_overtime_pays_27_percent_to_60_hours(
    week: int | None, before: int, paid: str
) -> None:
    """27% to the 60th weekly hour, 30% beyond; the continuous 30% beyond 48."""
    assert _overtime(week, before) == Decimal(paid)
