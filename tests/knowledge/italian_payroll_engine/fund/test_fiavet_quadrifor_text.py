"""FIAVET art. 141 (signed 2019 text, p. 56): Quadrifor.

"Il contributo annuo a favore di Quadrifor è pari a euro 75,00, di cui euro
50,00 a carico dell'azienda ed euro 25,00 a carico del Quadro."

A QA quadro, March 2026: a twelfth a month, 50 / 12 = 4.17 and 25 / 12 = 2.08.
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

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_HIRED = date(2025, 1, 1)


def test_quadrifor_posts_a_twelfth_of_each_share() -> None:
    """4.17 from the employer, 2.08 from the quadro."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="QA",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10), contractual_funds=frozenset({"quadrifor"})
            ),
        )
    )
    posted = {
        e.account: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("quadrifor")
    }
    assert posted == {
        AccountKind.BILATERAL_FUND_EMPLOYER: Decimal("4.17"),
        AccountKind.BILATERAL_FUND_EMPLOYEE: Decimal("2.08"),
    }
