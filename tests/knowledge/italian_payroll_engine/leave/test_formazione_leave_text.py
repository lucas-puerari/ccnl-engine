"""Formazione professionale art. 42: ferie of 32 days and 4 of the holidays.

CCNL 2024-2027, PDF p. 50: "la settimana lavorativa è considerata di 6 giorni
lavorativi"; "un periodo annuale retribuito di ferie pari a 32 giorni
lavorativi [...] i periodi eccedenti i 15 giorni di calendario saranno
considerati mese intero"; c. 4, "4 giornate di ferie in sostituzione di tutte
le festività soppresse".  (32 + 4) / 12 = 3 days a month, 36 twelfths of a
day.  From 16 March the month has 16 days of service, from 17 March 15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("formazione-professionale")


@pytest.mark.parametrize(
    ("hired", "twelfths"),
    [
        (date(2020, 1, 1), "36"),
        (date(2026, 3, 16), "36"),
        (date(2026, 3, 17), "0"),
    ],
    ids=["whole-month", "sixteen-days", "fifteen-days"],
)
def test_the_ferie_of_a_month(hired: date, twelfths: str) -> None:
    """Three days a month of the 32 and the 4, past fifteen days of service."""
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="formazione-professionale",
                level_code="V",
                category=WorkerCategory.IMPIEGATO,
                seniority=new_hire(2026),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
        )
    )
    accrued = sum(
        (
            balance.accrued_twelfths
            for balance in result.closing_state.accrual.leave.balances
            if balance.bucket is LeaveBucket.FERIE
        ),
        Decimal(0),
    )

    assert accrued == Decimal(twelfths)
