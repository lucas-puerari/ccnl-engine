"""The waiter who chose the fixed pay in place of the service percentage.

CCNL Pubblici esercizi of 8 February 2018, art. 176 (PDF p. 124): "(1) Il
personale tavoleggiante ha facoltà di optare per la retribuzione fissa in
luogo della percentuale di servizio. (2) Col passaggio a paga fissa il
personale suddetto ha diritto alla paga base nazionale prevista dalla tabella
di cui all'articolo 161, all'indennità di contingenza e a tutti gli altri
trattamenti economici e normativi previsti dal presente Contratto [...] per
il personale retribuito a paga fissa dello stesso livello retributivo."

A waiter of level 4 without roles, June 2026: 1,692.69; the 14th of July
2026, whole and not at the 70% of art. 178: 1,692.69.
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

_CCNL = "pubblici-esercizi-fipe-angem"
_HIRED = date(2025, 1, 1)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    "run",
    [PayrollRun.regular(2026, 6), PayrollRun.fourteenth(2026, 6)],
    ids=["month", "fourteenth"],
)
def test_the_fixed_pay_is_the_table_of_the_level(run: PayrollRun) -> None:
    """Art. 176 c. 2: the treatment of the fixed-pay staff of the same level."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )

    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("1692.69")
    ]
