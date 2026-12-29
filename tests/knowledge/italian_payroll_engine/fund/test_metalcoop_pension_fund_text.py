"""Metalmeccanica cooperative Sez. Quarta Tit. IV art. 15 (p. 114).

"le aziende contribuiscono con un'aliquota pari al 2% dei minimi
contrattuali ... versando una contribuzione almeno pari all'1,2% del minimo
contrattuale ... con decorrenza dal 1° giugno 2025, il contributo a carico
azienda verrà elevato al 2,3%."

Level C3, minimum 2173.17 in March 2026 and 2216.63 from June 2026:
employer 2.3% = 49.98 and 50.98, worker 1.2% = 26.08 and 26.60.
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
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

pytestmark = pytest.mark.census("metalmeccanica-cooperative")

_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize(
    ("month", "employer", "employee"),
    [(3, "49.98", "26.08"), (7, "50.98", "26.60")],
    ids=["march-2026", "july-2026"],
)
def test_previdenza_cooperativa_on_the_minimum(
    month: int, employer: str, employee: str
) -> None:
    """2.3% from the employer and 1.2% from the worker, on the minimum."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanica-cooperative",
                level_code="C3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    fund_code="PREVIDENZA_COOPERATIVA",
                    employee_rate=Decimal("0.012"),
                    tfr_to_fund=True,
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
        )
    )
    posted = {
        e.entry_id.rsplit("_", 1)[0]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("pension_fund_")
    }
    assert posted == {
        "pension_fund_employer": Decimal(employer),
        "pension_fund_employee": Decimal(employee),
    }
