"""Turismo arts. 160 c. 4 and 161 c. 6, ipotesi of 5 July 2024, pp. 45-46.

The renewal text has sha256 a84052fc9e30.

Art. 160 c. 4: "i periodi di congedo di maternità e paternità ("alternativo"
e "obbligatorio") nonché i periodi di congedo parentale saranno computati ai
fini dell'integrale maturazione e corresponsione della tredicesima
mensilità"; the former 20% of the 1953 decree is struck out.  Art. 161
c. 6: "A decorrere dal 1° luglio 2024" maternity and paternity count for the
quattordicesima; the parental leave only "A decorrere dal 1° dicembre 2027".

Level 4, hired 1 January 2026, leaving on 31 March: with a leave in the
quarter, each extra month still accrues three twelfths.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    WorkEvent,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

_PATERNITY_DAYS = tuple(date(2026, 2, d) for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13))


def _ratei(event: WorkEvent) -> dict[str, Decimal]:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        run=PayrollRun.regular(2026, 3),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
    )
    accruals = run_settlements(request, load_ccnl("turismo-federalberghi"))
    return {a.kind.value: a.accrued * a.scale for a in accruals}


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    "event",
    [
        MaternityLeaveEvent(date(2026, 1, 1), date(2026, 2, 28)),
        PaternityLeaveEvent(_PATERNITY_DAYS),
    ],
    ids=["maternity", "paternity"],
)
def test_the_leave_keeps_both_extra_months(event: WorkEvent) -> None:
    """January to March: three twelfths of the 13th and of the 14th."""
    assert _ratei(event) == {"thirteenth": Decimal(3), "fourteenth": Decimal(3)}


@pytest.mark.census("turismo-federalberghi")
def test_a_parental_leave_keeps_the_13th_and_cuts_the_14th() -> None:
    """March in parental leave, before 1 December 2027: 13th 3/12, 14th 2/12."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2025, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
    )

    assert _ratei(leave) == {"thirteenth": Decimal(3), "fourteenth": Decimal(2)}
