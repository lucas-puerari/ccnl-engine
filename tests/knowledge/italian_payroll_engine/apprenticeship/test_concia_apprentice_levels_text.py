"""Concia art. 25: the periods and the pay of the apprentices.

Definitive text of 21 January 2021 (PDF p. 40): three periods of 12 months, of
10 to E2; two steps below, one below, then the pay of the destination.  A step
is a category with its organisational position (art. 26, p. 48).

March 2026, minimo, position allowance and EDR: F 1,699.63, E3 1,794.04, E2
1,876.90, E1 1,951.81, D2 2,052.32, D1 2,175.99, C2 2,245.15, C1 2,356.47.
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


@pytest.mark.census("concia-unic")
@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("E2", 9, "1699.63"),
        ("E2", 10, "1794.04"),
        ("E2", 20, "1876.90"),
        ("E1", 11, "1794.04"),
        ("E1", 12, "1876.90"),
        ("E1", 24, "1951.81"),
        ("D2", 11, "1876.90"),
        ("D2", 12, "1951.81"),
        ("D2", 24, "2052.32"),
        ("D1", 11, "1951.81"),
        ("D1", 12, "2052.32"),
        ("D1", 24, "2175.99"),
        ("C2", 12, "2175.99"),
        ("C2", 24, "2245.15"),
        ("C1", 12, "2245.15"),
        ("C1", 24, "2356.47"),
        ("B2", 12, "2356.47"),
        ("B2", 24, "2504.37"),
        ("B1", 12, "2504.37"),
        ("B1", 24, "2726.38"),
        ("A", 12, "2726.38"),
        ("A", 24, "2973.75"),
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
                ccnl_id="concia-unic",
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
