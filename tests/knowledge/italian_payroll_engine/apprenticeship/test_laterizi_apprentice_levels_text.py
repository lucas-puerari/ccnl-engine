"""Laterizi art. 9: the levels of the apprentices of the highest category.

CCNL of 12 February 2020 (PDF pp. 24-25): two levels below for 12 months, one
for 12, then the pay of the destination.  The scale has 8 levels (art. 5, p.
16) and a quadro is of category AS with an allowance (art. 7, p. 17): the
table has one row, "AS-ASQ", so both start at B and pass to A.

March 2026: B 2,180.81, A 2,558.72, AS 2,947.79.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("laterizi-industria-f021")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("AS", 11, "2180.81"),
        ("AS", 12, "2558.72"),
        ("AS", 24, "2947.79"),
        ("ASQ", 11, "2180.81"),
        ("ASQ", 12, "2558.72"),
    ],
)
def test_the_pay_of_each_period(level: str, months: int, pay: str) -> None:
    """The last month of a period and the first of the next one."""
    hired = date(2026, 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="laterizi-industria-f021",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(months_elapsed=months),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )

    assert result.period_gross == Decimal(pay)
