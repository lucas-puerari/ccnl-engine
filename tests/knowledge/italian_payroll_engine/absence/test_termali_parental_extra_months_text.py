"""Termali arts. 10 VI and 37 IV-V (CCNL 8 October 2024, PDF pp. 19, 47).

Art. 37 IV: "i periodi di congedo parentale sono computati ai fini della
maturazione e della corresponsione della tredicesima mensilità".  V: "A far
data dal 1° dicembre 2027 i periodi di congedo parentale sono computati ai
fini della maturazione e della corresponsione della quattordicesima
mensilità".

Level 4, hired on 1 January, leaving on 31 March, March in parental leave:
in 2026 the 13th accrues three twelfths and the 14th two; in 2028 both
accrue three.  A maternity leave keeps both in 2026.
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
    WorkEvent,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("aziende-termali-federterme")

_CCNL = "aziende-termali-federterme"


def _ratei(year: int, event: WorkEvent) -> dict[str, Decimal]:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=year, month=3),
        payment_date=date(year, 3, 27),
        ccnl_id=_CCNL,
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        run=PayrollRun.regular(year, 3),
        employment_period=EmploymentPeriod(date(year, 1, 1), date(year, 3, 31)),
    )
    accruals = run_settlements(request, load_ccnl(_CCNL))
    return {a.kind.value: a.accrued * a.scale for a in accruals}


def _parental(year: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(year, 3, 1),
        date(year, 3, 31),
        date(year - 1, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
    )


@pytest.mark.parametrize(
    ("year", "fourteenth"),
    [(2026, Decimal(2)), (2028, Decimal(3))],
    ids=["before-december-2027", "after"],
)
def test_a_parental_leave_accrues_the_14th_from_december_2027(
    year: int, fourteenth: Decimal
) -> None:
    """March in parental leave: the 13th always, the 14th from 1/12/2027."""
    assert _ratei(year, _parental(year)) == {
        "thirteenth": Decimal(3),
        "fourteenth": fourteenth,
    }


def test_a_maternity_leave_keeps_both_extra_months() -> None:
    """January and February in maternity leave in 2026: three of each."""
    leave = MaternityLeaveEvent(date(2026, 1, 1), date(2026, 2, 28))

    assert _ratei(2026, leave) == {"thirteenth": Decimal(3), "fourteenth": Decimal(3)}


def test_the_bundle_states_the_day() -> None:
    """Only the quattordicesima, from 1 December 2027."""
    accrual = load_ccnl(_CCNL).parameters.parental_leave_accrual

    assert accrual is not None
    assert ({k.value for k in accrual.kinds}, accrual.accrues_from) == (
        {"fourteenth"},
        date(2027, 12, 1),
    )
