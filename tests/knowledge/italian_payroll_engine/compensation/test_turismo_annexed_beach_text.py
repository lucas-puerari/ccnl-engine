"""Turismo, the beach annexed to a hotel: art. 155 c. 4 and art. 111 c. 2.

2010 scan p. 139: "Il personale extra assunto negli stabilimenti balneari
per prestazioni temporanee, per rinforzi o sostituzioni, ha diritto alla
retribuzione maggiorata del 20 per cento"; p. 114: "Per gli Stabilimenti
Balneari la riduzione dell'orario annuale sarà, invece pari a 108 ore",
104 elsewhere.  The scope of 5 July 2024 keeps the beaches annexed to a
hotel (art. 1 I b, p. 4) and leaves out those that stand alone.  Neither
clause says whether it reaches the annexed ones: read as reaching them, the
reading more favourable to the worker.

- An extra of level 5, eight hours in July 2026: 8 x 14.85 x 1.20 = 142.56;
  on the other reading, and in the hotel, 8 x 14.85 = 118.80.
- A month of service accrues a twelfth of 108 hours, not of 104.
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
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

_BEACH = "stabilimenti_balneari"
_WHERE = [(_BEACH, "142.56"), (None, "118.80")]


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
@pytest.mark.parametrize(("subsector", "pay"), _WHERE, ids=["beach", "hotel"])
def test_the_extra_of_a_beach_has_a_fifth_more(
    ccnl: str, subsector: str | None, pay: str
) -> None:
    """The hourly table of art. 155 c. 3, raised in a beach only."""
    hours = Decimal(8)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="5",
                contract_type=FixedTerm(renewals=0),
                employment_period=EmploymentPeriod(date(2026, 7, 1)),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
                roles=frozenset({"extra"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(hours, services=(hours,))
            ),
        )
    )

    assert amount(result, "base_salary_2026-07-regular") == Decimal(pay)


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
@pytest.mark.parametrize(
    ("subsector", "hours"), [(_BEACH, 108), (None, 104)], ids=["beach", "hotel"]
)
def test_the_beach_accrues_a_hundred_and_eight_hours(
    ccnl: str, subsector: str | None, hours: int
) -> None:
    """One month: a twelfth of the yearly hours of the sub-sector."""
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        hired=date(2026, 3, 1),
        employer={"subsector": subsector},
    )
    assert result.closing_state is not None
    (rol,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    ]

    assert rol.accrued_twelfths == hours
