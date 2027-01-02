"""Autoferrotranvieri apprentices accrue the scatti from the day of the hire.

Art. 22 c. 10 of the accordo of 28 November 2015 (p. 39): "l'intero periodo di
apprendistato professionalizzante è utile ai fini della maturazione
dell'anzianità di servizio".  The older text left the first 24 months out.  C.
9 (p. 38) gives an apprentice "gli istituti previsti dal presente contratto, in
quanto applicabili" and does not name the scatti among the pay items: they are
paid as they fall due, the reading more favourable to the worker.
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

_HIRED = date(2022, 1, 1)


def _seniority(months: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="autoferrotranvieri-internavigatori",
                level_code="140",
                contract_type=Apprentice(months_elapsed=50),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact(
                    months, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("seniority")),
        Decimal(0),
    )


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(
    ("months", "amount"), [(50, "42.92"), (26, "21.46"), (22, "0")]
)
def test_the_apprentice_takes_the_scatti_of_the_level(months: int, amount: str) -> None:
    """Parametro 140: 21.46 for each two years from the hire."""
    assert _seniority(months) == Decimal(amount)
