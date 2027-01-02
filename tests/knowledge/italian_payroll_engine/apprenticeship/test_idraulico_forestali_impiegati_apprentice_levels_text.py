"""Sistemazioni idraulico-forestali art. 7: the apprentices for level 2 and the 6th.

Text 2021-2024 (PDF pp. 31-32): two levels below for 12 months, one for 12,
then the destination.  A quadro is a clerk "nell'ambito del predetto livello",
the 6th, with an allowance (art. 36, p. 69).  To level 2 the table has 20
months and only level 1 is below.

March 2026: level 1 1,325.73, 2 1,433.46, 4 1,617.94 (1,527.57 + 90.37),
5 1,759.46, 6 2,018.65, allowance of the quadri 103.00.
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


@pytest.mark.census("sistemazioni-idraulico-forestali-impiegati")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("I2", 19, "1325.73"),
        ("I2", 20, "1433.46"),
        ("I6", 11, "1617.94"),
        ("I6", 12, "1759.46"),
        ("I6", 24, "2018.65"),
        ("I6Q", 11, "1617.94"),
        ("I6Q", 12, "1759.46"),
        ("I6Q", 24, "2121.65"),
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
                ccnl_id="sistemazioni-idraulico-forestali-impiegati",
                level_code=level,
                category=WorkerCategory.QUADRO
                if level == "I6Q"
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
