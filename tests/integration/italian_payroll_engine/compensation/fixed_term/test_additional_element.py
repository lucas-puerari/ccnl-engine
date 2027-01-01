"""The elemento aggiuntivo of the OTD, art. 54-bis (verbale 28/05/2026, p. 34).

From 1 January 2027 an OTD with three consecutive years of 150 days with the
employer is paid 0.4% of the salario contrattuale on the hours.  Area2,
100 hours: before 2027 or with two years nothing; with three, 0.4% of the
same base the terzo elemento is paid on.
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
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire


def _run(year: int, years: int | None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=year, month=3),
            payment_date=date(year, 3, 27),
            employment=Employment(
                ccnl_id="operai-agricoli-florovivaisti",
                level_code="Area2",
                seniority=new_hire(2022),
                roles=frozenset(),
                contract_type=FixedTerm(renewals=0, qualifying_years=years),
                employment_period=EmploymentPeriod(date(2022, 3, 1)),
                weekly_hours=WeeklyHours(Decimal(39)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                ordinary_hours_worked=ContributableHours(Decimal(100)),
            ),
        )
    )


def _percentages(result: PeriodResult) -> list[str]:
    return [
        i.item_id.split("_")[0]
        for i in result.pay_items
        if i.kind == "hourly_percentage_earning"
    ]


def test_2026_pays_the_terzo_elemento_alone() -> None:
    """Before 2027 the element is not in force, whatever the years."""
    assert _percentages(_run(2026, None)) == ["terzo"]


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_100_hours_of_2027_in_the_fourth_year() -> None:
    """Art. 54 bis: 1,398.09 / 169 x 100 = 827.27, and 0.4% of it, 3.31."""
    paid = [
        i.amount for i in _run(2027, 3).pay_items if "elemento_agg" in i.item_id.lower()
    ]

    assert paid == [Decimal("3.31")]
