"""Distribuzione cooperativa art. 75: the levels of the apprentices.

Agreement of 29 March 2024 (CNEL 183889, PDF p. 43): two levels below for the
first 24 months and one level below for the rest, to levels 4 to 1; to level 5
level 6 for the whole training.  Art. 80
(pp. 44-45) lists the "3° livello super" and the "4° livello super" among the
levels, so 4S and 3S are counted, the reading more favourable to the worker.

March 2026: 6 1,378.97, 5 1,641.48, 4 1,764.02, 4S 1,859.91, 3 1,965.31, 3S
2,078.62, 2 2,271.38.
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


@pytest.mark.census("distribuzione-cooperativa-ancc")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("5", 6, "1378.97"),
        ("4", 23, "1378.97"),
        ("4", 24, "1641.48"),
        ("4S", 23, "1641.48"),
        ("4S", 24, "1764.02"),
        ("3", 23, "1764.02"),
        ("3", 24, "1859.91"),
        ("3S", 23, "1859.91"),
        ("3S", 24, "1965.31"),
        ("2", 23, "1965.31"),
        ("2", 24, "2078.62"),
        ("1", 23, "2078.62"),
        ("1", 24, "2271.38"),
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
                ccnl_id="distribuzione-cooperativa-ancc",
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
