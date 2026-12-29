"""Pelli arts. 72 and 101: the first period of the apprentice for the 3rd level.

Definitive text of 22 December 2023 (PDF p. 106): two levels below, so level
1.  Its minimo is in the renewal signed on 26 May 2023 (PDF p. 12): 1,379.86
from 1 December 2025.  The definitive text leaves the cell blank (p. 137).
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


@pytest.mark.census("pelli-cuoio-industria-assopellettieri")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("3", 10, "1379.86"),
        ("3", 11, "1814.00"),
        ("3", 23, "1911.70"),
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
                ccnl_id="pelli-cuoio-industria-assopellettieri",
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
