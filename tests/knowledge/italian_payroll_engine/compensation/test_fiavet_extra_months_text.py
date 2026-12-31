"""Fiavet 2024 renewal PDF pp. 27-28, arts. 157 and 158.

Christmas pays a month's current wages; July pays June 30 wages for a
July-June window. Art. 157 c. 4 protects maternity, both paternity leaves
and parental leave; Art. 158 c. 6 protects maternity and paternity from
signature but parental leave only from 1 December 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    AbsenceEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _ratei(start: date, end: date, event: WorkEvent) -> dict[str, Decimal]:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=end.year, month=end.month),
        payment_date=end,
        ccnl_id=_AGREEMENT,
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        run=PayrollRun.regular(end.year, end.month),
        employment_period=EmploymentPeriod(start, end),
    )
    accruals = run_settlements(request, load_ccnl(_AGREEMENT))
    return {a.kind.value: a.accrued * a.scale for a in accruals}


def test_july_fourteenth_and_christmas_thirteenth_pay_a_month() -> None:
    """June level 4: 1640.69 paid in July; December level 4: 1680.69."""
    june = run("fourteenth", 6, ccnl=_AGREEMENT)
    christmas = run("thirteenth", 12, ccnl=_AGREEMENT)
    assert june.period_gross == Decimal("1640.69")
    assert christmas.period_gross == Decimal("1680.69")


def test_unpaid_absence_reduces_both_ratei() -> None:
    """All of February unpaid: January and March give 2/12, or EUR 273.45 each."""
    absence = AbsenceEvent(
        date(2026, 2, 1),
        Decimal(160),
        end_date=date(2026, 2, 28),
        working_days=20,
        reason="unpaid_leave",
    )
    assert _ratei(date(2026, 1, 1), date(2026, 3, 31), absence) == {
        "thirteenth": Decimal(2),
        "fourteenth": Decimal(2),
    }


@pytest.mark.parametrize(
    "event",
    [
        MaternityLeaveEvent(date(2026, 1, 1), date(2026, 2, 28)),
        PaternityLeaveEvent(
            tuple(date(2026, 2, d) for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13))
        ),
    ],
    ids=["maternity", "paternity"],
)
def test_maternity_and_paternity_keep_both_payments_whole(event: WorkEvent) -> None:
    """Jan-Mar: three twelfths of EUR 1640.69 = EUR 410.17 for each payment."""
    assert _ratei(date(2026, 1, 1), date(2026, 3, 31), event) == {
        "thirteenth": Decimal(3),
        "fourteenth": Decimal(3),
    }


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        (
            date(2027, 11, 1),
            date(2027, 11, 30),
            {"thirteenth": Decimal(1), "fourteenth": Decimal(0)},
        ),
        (date(2027, 12, 1), date(2027, 12, 31), {"fourteenth": Decimal(1)}),
    ],
    ids=["before-december-2027", "from-december-2027"],
)
def test_parental_leave_fourteenth_switches_in_december_2027(
    start: date, end: date, expected: dict[str, Decimal]
) -> None:
    """November: 0 fourteenth and EUR 142.56 thirteenth; December: EUR 145.89 each."""
    leave = ParentalLeaveEvent(
        start, end, date(2026, 6, 1), ParentalLeaveTaken(0, 0, 0)
    )
    assert _ratei(start, end, leave) == expected
