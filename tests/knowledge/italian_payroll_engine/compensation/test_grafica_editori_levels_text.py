"""Grafica: the editori levels (CCNL 19 January 2021 and ipotesi 19 December 2023).

Minimo editori at 1 October 2022 (Parte Settima art. 1, p. 146), plus the
contingenza of the editori levels (Allegato 1, p. 150), plus the EDR of 10.33
(p. 147), plus the TEM increments of the ipotesi (p. 19: March 2024, October
2024, May 2025, October 2025, July 2026).  Level 2: 1630.80 + 533.19 + 10.33
+ 200 = 2374.32 in March 2026, + 52 = 2426.32 from July 2026.  Scatti
(Parte seconda and terza art. 9): levels 1 and 2 16.01, level 8 10.33.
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
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("grafica-editoria-aieg")


def _earnings(level: str, month: int, hired: date) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="grafica-editoria-aieg",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(30)),
        )
    )
    return {
        i.kind: i.amount
        for i in result.pay_items
        if i.kind in {"base_salary_earning", "seniority_earning"}
    }


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("EDQ", "2790.87"),
        ("ED1", "2780.28"),
        ("ED2", "2426.32"),
        ("ED3", "2307.00"),
        ("ED4", "2186.76"),
        ("ED5", "2063.70"),
        ("ED6", "1804.85"),
        ("ED7", "1602.87"),
        ("ED8", "1424.42"),
    ],
    ids=[
        "q",
        "level-1",
        "level-2",
        "level-3",
        "level-4",
        "level-5",
        "level-6",
        "level-7",
        "level-8",
    ],
)
def test_the_editori_minimum_from_july_2026(level: str, amount: str) -> None:
    """Minimo 2022, contingenza, EDR and the five TEM increments."""
    paid = _earnings(level, 7, date(2026, 1, 1))
    assert paid == {"base_salary_earning": Decimal(amount)}


def test_level_2_in_march_2026_before_the_last_increment() -> None:
    """1630.80 + 533.19 + 10.33 + 200 = 2374.32."""
    paid = _earnings("ED2", 3, date(2026, 1, 1))
    assert paid == {"base_salary_earning": Decimal("2374.32")}


@pytest.mark.parametrize(
    ("level", "scatti"),
    [("ED2", "48.03"), ("ED8", "30.99")],
    ids=["level-2-16-01", "level-8-10-33"],
)
def test_the_editori_scatti(level: str, scatti: str) -> None:
    """Three bienni from January 2020 by July 2026."""
    paid = _earnings(level, 7, date(2020, 1, 1))
    assert paid["seniority_earning"] == Decimal(scatti)
