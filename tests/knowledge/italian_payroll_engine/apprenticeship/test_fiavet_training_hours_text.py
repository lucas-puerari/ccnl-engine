"""The FIAVET apprentice's training outside the shift.

CCNL of 24 July 2019, art. 65 c. 4 (p. 33): "Qualora l'attività formativa
si svolga al di fuori del turno di lavoro, le ore di formazione saranno
retribuite, fermo restando che le stesse non rientrano nel computo
dell'orario di lavoro."

A level 4 apprentice in the first period (80%) in March 2026 is paid
1,640.69 x 0.80 = 1,312.55. Six hours of training outside the shift are paid
at the apprentice's hour, no premium (art. 146: divisor 172):
1,312.55 / 172 x 6 = 45.7866, EUR 45.79, an ordinary earning, not overtime.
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
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 2, 1)


@pytest.mark.census("agenzie-viaggio-fiavet")
def test_the_training_hours_are_paid_at_the_apprentice_hour() -> None:
    """Paid at the apprentice's hourly pay, no premium, not overtime."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Apprentice(months_elapsed=1),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(TrainingHoursEvent(date(2026, 3, 10), Decimal(6)),)
            ),
        )
    )
    items = result.pay_items
    paid = {i.kind: i.amount for i in items if i.item_id.endswith("_training")}
    assert paid == {"one_off_earning": Decimal("45.79")}
    assert not [i for i in items if i.kind == "overtime_earning"]
