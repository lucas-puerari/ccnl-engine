"""Hand oracle: the Chimica apprentice, one category below, at the minimo.

Stesura of 22/9/2012 art. 3 A (CNEL n. 468, p. 22): "il contratto è
suddiviso in due periodi di uguale durata": first "Una categoria inferiore
a quella di destinazione", then "Categoria di destinazione", both at the
"Minimo contrattuale senza I.P.O.".  From 1 December 2025 the minimo of
category E is 1815.87 and of category D 2008.03 (renewal of 2025, p. 48).
The first half pays the highest position of the category below (E1 for a
D destination); the month of the midpoint of an odd programme is paid as
the second half (worker-favourable reading).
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
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_ID = "chimica-farmaceutica-federchimica"
_HIRED = date(2026, 1, 1)


def _gross(months: int, *, premium: bool) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="D2",
                contract_type=Apprentice(months_elapsed=months, programme_months=12),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=premium
            ),
        )
    )
    return result.period_gross


@pytest.mark.parametrize(
    ("months", "premium", "gross"),
    [
        (2, True, "1815.87"),  # the minimo of E, no IPO of E1
        (8, True, "2008.03"),  # the minimo of D, no IPO of D2
        (2, False, "1841.87"),  # 1815.87 + the elemento perequativo of E, 26
        (8, False, "2039.03"),  # 2008.03 + the elemento perequativo of D, 31
    ],
)
def test_march_2026_pays_the_minimo_of_the_category(
    months: int, premium: bool, gross: str
) -> None:
    """A D2 apprentice of 12 months in March 2026, by half."""
    assert _gross(months, premium=premium) == Decimal(gross)
