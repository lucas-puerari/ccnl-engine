"""Pelli Parte Sellerie art. 104 (definitive text 22/12/2023, PDF pp. 151-152).

"Per le ore di lavoro a squadre, ivi compresa la mezz'ora di riposo, verrà
corrisposta una maggiorazione pari all'1,05% della retribuzione di fatto."
The saddlery of automobiles and cycles alone (subsector ``sellerie``); and,
by art. 76 of the Parte generale (PDF pp. 117-118), "Ai lavoratori
discontinui operanti su turni avvicendati nell'arco delle 24 ore si applica
la normativa dell'art. 104 [...] ai soli fini della maggiorazione dell'1,05%",
in every sector (``Employment.roles`` ``discontinuo``).

Level 4, March 2026: retribuzione di fatto 2,000.26 / 173 = 11.5622 an hour;
eight squad hours, day or night, at 1.05% = 0.97.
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

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")

_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize(
    ("kind", "subsector", "roles"),
    [
        (ShiftKind.DAY, "sellerie", frozenset()),
        (ShiftKind.NIGHT, "sellerie", frozenset()),
        (ShiftKind.DAY, None, frozenset({"discontinuo"})),
        (ShiftKind.NIGHT, None, frozenset({"discontinuo"})),
    ],
    ids=["sellerie-day", "sellerie-night", "discontinuous-day", "discontinuous-night"],
)
def test_squad_hours_take_1_05_percent_of_the_retribuzione_di_fatto(
    kind: ShiftKind, subsector: str | None, roles: frozenset[str]
) -> None:
    """Eight squad hours at 1.05% of the hourly retribuzione di fatto: 0.97."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pelli-cuoio-industria-assopellettieri",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            facts=PeriodFacts(
                events=(ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=kind),)
            ),
        )
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal("0.97")]
    base = next(i.amount for i in result.pay_items if i.item_id.startswith("base_"))
    assert base == Decimal("2000.26")
