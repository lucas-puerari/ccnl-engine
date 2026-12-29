"""FIAVET art. 64: the pay of the professionalising apprentice (2019 text, p. 33).

"primo anno: 80%; secondo anno: 85%; terzo anno: 90%; dal quarto anno: 95%.
La retribuzione degli apprendisti del 95% si applica nei casi in cui la
durata massima del contratto di apprendistato professionalizzante è
superiore a 36 mesi e per la quarta annualità dei percorsi di apprendistato
in cicli stagionali."

Level 4, September 2026, minimum 1680.69: 35 months done (third year) 90% =
1512.62; 36 months done (fourth year) 95% = 1596.66.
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

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_HIRED = date(2026, 1, 1)


def _base(months: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Apprentice(months_elapsed=months),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return next(i.amount for i in result.pay_items if i.item_id.startswith("base_"))


@pytest.mark.parametrize(
    ("months", "amount"),
    [(0, "1344.55"), (12, "1428.59"), (35, "1512.62"), (36, "1596.66")],
    ids=["first-year-80", "second-year-85", "third-year-90", "fourth-year-95"],
)
def test_the_year_of_the_apprenticeship_sets_the_share(
    months: int, amount: str
) -> None:
    """80, 85, 90 and, from the fourth year, 95% of 1680.69."""
    assert _base(months) == Decimal(amount)
