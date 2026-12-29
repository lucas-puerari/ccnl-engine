"""Terme Federterme art. 13 II: the pay of the apprentices of levels 3 to 5.

CCNL of 8 October 2024 (PDF pp. 22-23): 36 months to level 3, 24 to levels 4
and 4 super, 18 to level 5; "nei restanti livelli spetta un inquadramento di
due livelli inferiori rispetto a quello finale per la prima metà del periodo
di formazione prevista e di un livello inferiore per la restante metà".  Level
4 super is not a level of the count: art. 15 I (p. 24) has "7 livelli e 9
parametri retributivi" and p. 27 names it "4° livello, Parametro superiore".

March 2026: level 6 1,346.49, 5 1,464.11, 4 1,581.38.  Towards 4 super the
levels are those of level 4; towards level 3, level 5 and then level 4.  Level
5 takes half the difference with level 6 in the second half (lett. g).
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

_IMPIEGATO, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("level", "category", "months", "pay"),
    [
        ("5", _IMPIEGATO, 8, "1346.49"),
        ("5", _IMPIEGATO, 9, "1405.30"),
        ("4", _IMPIEGATO, 11, "1346.49"),
        ("4", _IMPIEGATO, 12, "1464.11"),
        ("4S", _OPERAIO, 11, "1346.49"),
        ("4S", _OPERAIO, 12, "1464.11"),
        ("3", _IMPIEGATO, 17, "1464.11"),
        ("3", _IMPIEGATO, 18, "1581.38"),
    ],
)
def test_the_two_halves_of_the_training(
    level: str, category: WorkerCategory, months: int, pay: str
) -> None:
    """The last month of the first half and the first of the second."""
    hired = date(2026, 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                category=category,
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
