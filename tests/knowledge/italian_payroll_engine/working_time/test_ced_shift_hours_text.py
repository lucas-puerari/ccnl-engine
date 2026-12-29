"""CED art. 111 lett. a (CCNL of 9 March 2022, p. 84): the shift premium.

"per tutti i lavoratori che effettuano lavoro a turni sarà riconosciuta una
maggiorazione del 15% calcolata sulla quota oraria della retribuzione di
fatto di cui all'articolo 168; tale maggiorazione sarà corrisposta per le
sole ore prestate in turni non coincidenti in tutto o in parte con il
normale orario di lavoro".  Level 3, March 2026: 1,861.71 / 173 = 10.7613
an hour; eight hours at 15% = 12.91, for a day or a night shift alike.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.inputs import ShiftKind, ShiftWorkEvent

pytestmark = pytest.mark.census("ced-assoced")

_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize("kind", [ShiftKind.DAY, ShiftKind.NIGHT], ids=["day", "night"])
def test_fifteen_percent_of_the_shift_hours(kind: ShiftKind) -> None:
    """Eight shift hours at 15% of the hourly quota: 12.91."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="ced-assoced",
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=kind),)
            ),
        )
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal("12.91")]
