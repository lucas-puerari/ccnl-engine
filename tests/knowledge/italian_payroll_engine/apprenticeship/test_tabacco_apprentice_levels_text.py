"""Tabacco art. 6: the levels of the apprentices.

CCNL 2025-2028 (PDF p. 24): two levels below in the first period, one in the
second, the destination in the third.  The scale has "sette categorie" (art.
12, p. 27) and the table has one row for level 4 and one for level 3: A and B
are two declaratorie of a category.  A category below is paid at A.

March 2026: 6 1,549.24, 5 1,672.50, 4A 1,763.68, 3A 2,051.04, 2 2,269.26.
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


@pytest.mark.census("tabacco-apti")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("4B", 9, "1549.24"),
        ("4B", 10, "1672.50"),
        ("4A", 9, "1549.24"),
        ("4A", 10, "1672.50"),
        ("4A", 22, "1763.68"),
        ("3B", 9, "1672.50"),
        ("3B", 10, "1763.68"),
        ("3B", 22, "1889.72"),
        ("3A", 9, "1672.50"),
        ("3A", 10, "1763.68"),
        ("3A", 22, "2051.04"),
        ("2", 9, "1763.68"),
        ("2", 10, "2051.04"),
        ("2", 22, "2269.26"),
        ("1", 9, "2051.04"),
        ("1", 10, "2269.26"),
        ("1", 20, "2526.13"),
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
                ccnl_id="tabacco-apti",
                level_code=level,
                category=WorkerCategory.OPERAIO
                if level[0] == "4"
                else WorkerCategory.IMPIEGATO,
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
