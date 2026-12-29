"""The Pubblici esercizi apprentice's training outside the shift.

CCNL of 8 February 2018, art. 65 c. 3 (PDF p. 72): "Qualora l'attività
formativa si svolga al di fuori del turno di lavoro, le ore di formazione
saranno retribuite, fermo restando che le stesse non rientrano nel computo
dell'orario di lavoro."

A level 4 apprentice in the first year (80%) in March 2026 is paid
1,652.69 x 0.80 = 1,322.15.  Six hours of training outside the shift are
paid at the apprentice's hour, no premium (art. 160: divisor 172 at 40 h):
1,322.15 / 172 = 7.686919; x 6 = 46.1215, EUR 46.12, an ordinary earning,
not overtime, so no overtime limit counts them.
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


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_training_hours_are_paid_at_the_apprentice_hour() -> None:
    """Paid at the apprentice's hourly pay, no premium, not overtime."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Apprentice(months_elapsed=1, track="professionalizzante"),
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
    assert paid == {"one_off_earning": Decimal("46.12")}
    assert not [i for i in items if i.kind == "overtime_earning"]
