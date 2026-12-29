"""CED art. 90, elastic clauses of part time (CCNL 9 March 2022, p. 78).

"Le ore di lavoro ordinarie richieste, a seguito dell'applicazione di
clausole elastiche verranno retribuite [...] in misura non inferiore alla
sola maggiorazione del 15% da calcolare sulla quota di retribuzione di
fatto di cui all'art. 171": the monthly pay divided by 173.

Level 4, March 2026, 1732.26 a month: 10.0131 an hour.  Two hours moved
take the premium alone, 2 x 0.15 x 10.0131 = 3.00; two hours added are
paid with it, 2 x 1.15 x 10.0131 = 23.03.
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
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HIRED = date(2025, 1, 1)


def _two_hours(kind: OvertimeKind) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="ced-assoced",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind),)
            ),
        )
    )
    (amount,) = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    return amount


@pytest.mark.census("ced-assoced")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, "3.00"),
        (OvertimeKind.ELASTIC_INCREASE, "23.03"),
    ],
    ids=["moved", "added"],
)
def test_elastic_hours_take_15(kind: OvertimeKind, amount: str) -> None:
    """Moved hours take the 15% alone, added hours the hour and the 15%."""
    assert _two_hours(kind) == Decimal(amount)
