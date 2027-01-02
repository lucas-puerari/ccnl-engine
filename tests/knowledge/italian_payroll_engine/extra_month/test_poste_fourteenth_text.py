"""Poste art. 68, p. 142: the 14th of the calendar year, paid the next March.

C. I: paid by 25 March, "di importo pari alla retribuzione mensile in
godimento al 31 dicembre dell'anno precedente a quello di erogazione".  C. II:
"tanti dodicesimi della stessa quanti sono i mesi di servizio" of the year "in
cui si matura", a part of a month of fifteen days or more counting as a month.

Level C, from September 2026: 1,432.56 + 524.86 = 1,957.42 (annex 9, p. 177).
Hired on 1 July 2026: 6/12, 978.71.  Leaving on 30 September 2026: 9/12,
1,468.07; from July to June it would be 3/12, 489.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_WORKER = {"level_code": "C", "category": WorkerCategory.IMPIEGATO}


@pytest.mark.parametrize(
    ("hired", "gross"),
    [(date(2015, 1, 1), "1957.42"), (date(2026, 7, 1), "978.71")],
    ids=["whole-year", "hired-in-july"],
)
def test_the_fourteenth_of_2026(hired: date, gross: str) -> None:
    """C. II: twelve and six twelfths of the pay of 31 December 2026."""
    result = run("fourteenth", 12, hired=hired, ccnl=_AGREEMENT, employment=_WORKER)
    assert result.period_gross == Decimal(gross)


def test_an_exit_in_september_is_owed_nine_twelfths() -> None:
    """C. II: 9/12 of 1,957.42 for the months from January to September."""
    result = run(
        "regular", 9, ended=date(2026, 9, 30), ccnl=_AGREEMENT, employment=_WORKER
    )
    paid = {
        i.month_number: i.amount
        for i in result.pay_items
        if i.kind == "extra_month_earning"
    }
    assert paid == {13: Decimal("1468.07"), 14: Decimal("1468.07")}


def test_the_fourteenth_is_paid_in_march_of_the_next_year() -> None:
    """C. I: the 14th of 2026 in a yearly plan, paid on 25 March 2027."""
    fourteenth = PayrollRun.fourteenth(2026, 12)
    hired = date(2015, 1, 1)
    plan = CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            level_code="C",
            category=WorkerCategory.IMPIEGATO,
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        payment_dates={fourteenth.run_id: date(2027, 3, 25)},
    )
    results = PayrollEngine.bundled().calculate_competence_year(plan).period_results
    (paid,) = [r for r in results if r.run == fourteenth]
    assert paid.payment_date == date(2027, 3, 25)
    assert paid.period_gross == Decimal("1957.42")
