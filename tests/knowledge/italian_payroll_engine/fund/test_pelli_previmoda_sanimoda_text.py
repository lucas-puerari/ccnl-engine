"""Pelli arts. 105 and 106 (CCNL 22 December 2023, PDF pp. 154-156).

Art. 105, Previmoda: "con decorrenza dal 1° luglio 2025 il contributo a
carico dell'azienda è elevato al 2,30%", the worker "pari a 1,50%", and "un
ulteriore 0,20% da calcolarsi sull'ERN" for the insurance: 2.50% of the
ERN, the minimum with the seniority increments.  Level 4, March 2026,
minimum 2000.26: 50.01 and 30.00; with 33.56 of increments, 2033.82: 50.85
and 30.51.

Art. 106, Sanimoda: 15 euro "a carico delle imprese" from January 2024 and
2 euro of LTC insurance from October 2023, 17 a month, with the 10% INPS
solidarity contribution (1.70).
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
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")


def _run(hired: date) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pelli-cuoio-industria-assopellettieri",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    fund_code="PREVIMODA",
                    employee_rate=Decimal("0.015"),
                    tfr_to_fund=True,
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(),
        )
    )


def _posted(result: PeriodResult, prefix: str) -> dict[str, Decimal]:
    return {
        e.entry_id.rsplit("_", 1)[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith(prefix)
    }


@pytest.mark.parametrize(
    ("hired", "employer", "employee"),
    [(date(2025, 1, 1), "50.01", "30.00"), (date(2016, 1, 1), "50.85", "30.51")],
    ids=["no-increments", "with-increments"],
)
def test_previmoda_on_the_ern(hired: date, employer: str, employee: str) -> None:
    """2.50% from the employer, 1.50% from the worker, on minimum and increments."""
    posted = {
        e.entry_id.rsplit("_", 1)[0]: e.amount
        for e in _run(hired).ledger_entries
        if e.entry_id.startswith("pension_fund_")
    }
    assert posted == {
        "pension_fund_employer": Decimal(employer),
        "pension_fund_employee": Decimal(employee),
    }


def test_sanimoda_and_ltc_seventeen_euro() -> None:
    """15 + 2 euro from the employer, with the 10% solidarity contribution."""
    posted = _posted(_run(date(2025, 1, 1)), "sanimoda_")
    assert posted == {"er": Decimal("17.00"), "solidarity": Decimal("1.70")}
