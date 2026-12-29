"""Metalmeccanica cooperative art. 16 and Allegato 6 (pp. 115, 167): Dircoop.

"con decorrenza dal 1° gennaio 2026, detto contributo sarà pari a 215,4 euro
annui a totale carico dell'azienda, comprensiva del premio LTC. - con
decorrenza dal 1° gennaio 2027, detto contributo sarà pari a 243 euro annui"

A twelfth a month from the employer, 17.95 in 2026 and 20.25 in 2027, and
the INPS solidarity of 10% on it.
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
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.results import AccountKind

pytestmark = pytest.mark.census("metalmeccanica-cooperative")

_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize(
    ("year", "month", "employer", "solidarity"),
    [(2026, 3, "17.95", "1.80"), (2027, 2, "20.25", "2.03")],
    ids=["2026-215-40", "2027-243"],
)
def test_dircoop_posts_a_twelfth_of_the_year(
    year: int, month: int, employer: str, solidarity: str
) -> None:
    """The employer share and its solidarity contribution."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanica-cooperative",
                level_code="C3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10), contractual_funds=frozenset({"dircoop"})
            ),
        )
    )
    posted = {
        e.account: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("dircoop")
    }
    assert posted == {
        AccountKind.BILATERAL_FUND_EMPLOYER: Decimal(employer),
        AccountKind.EMPLOYER_CONTRIBUTIONS: Decimal(solidarity),
    }
