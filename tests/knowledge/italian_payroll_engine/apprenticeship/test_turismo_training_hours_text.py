"""The Turismo apprentice's training outside the shift: paid, not working time.

Accord on the apprenticeship of 17 April 2012, art. 6 c. 3 (p. 4), as art.
59 c. 5 of the CCNL of 20 February 2010 (p. 92): "Qualora l'attività
formativa si svolga al di fuori del turno di lavoro, le ore di formazione
saranno retribuite, fermo restando che le stesse non rientrano nel computo
dell'orario di lavoro."

A level 4 apprentice in the first year (80% of the bundle's track) in March
2026 is paid 1,660.69 x 0.80 = 1,328.55.  Six hours of training outside the
shift are paid at the apprentice's own hour, with no premium (CCNL divisor
172): 1,328.55 / 172 = 7.724128; x 6 = 46.3448, EUR 46.34, an
ordinary earning (``one_off_earning``), not overtime.  A worker who is not an
apprentice has no such hours under the clause.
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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 2, 1)


def _run(contract: Apprentice | Permanent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=contract,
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


@pytest.mark.census("turismo-federalberghi")
def test_the_training_hours_are_paid_at_the_apprentice_hour() -> None:
    """Paid at the apprentice's hourly pay, no premium, not overtime."""
    items = _run(Apprentice(months_elapsed=1)).pay_items
    paid = {i.kind: i.amount for i in items if i.item_id.endswith("_training")}
    assert paid == {"one_off_earning": Decimal("46.34")}
    assert not [i for i in items if i.kind == "overtime_earning"]


@pytest.mark.census("turismo-federalberghi")
def test_a_worker_not_an_apprentice_has_no_such_hours() -> None:
    """The clause is the apprenticeship's."""
    with pytest.raises(InvalidInputError, match="apprentices"):
        _run(Permanent())
