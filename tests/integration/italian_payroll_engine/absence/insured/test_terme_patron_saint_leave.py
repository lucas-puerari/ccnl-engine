"""The patron saint's day in a maternity leave, for the operaie alone (Terme)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.holiday.category.rules import (
    HOLIDAY_CATEGORY_UNKNOWN,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ID = "aziende-termali-federterme"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_EMPLOYER = EmployerProfile(headcount=Headcount(20), patron_saint_day="03-24")


def _leave(category: WorkerCategory | None) -> PeriodResult:
    hired = date(2018, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id=_ID,
                level_code="5",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=_EMPLOYER,
            facts=PeriodFacts(
                events=(MaternityLeaveEvent(date(2026, 2, 2), date(2026, 7, 2)),)
            ),
        )
    )


@pytest.mark.parametrize(
    ("category", "topped", "asked"), [(_O, True, 0), (_I, False, 0), (None, False, 1)]
)
def test_the_run_pays_or_asks_the_day(
    category: WorkerCategory | None, topped: bool, asked: int
) -> None:
    """The employer's part of the leave is the patron saint's day alone."""
    result = _leave(category)
    (found,) = (d for d in result.decisions if d.capability == "maternity_leave")

    assert (found.inputs["integration"] == Decimal("22.72")) is topped
    assert (found.inputs["integration"] == Decimal(0)) is not topped
    assert [i.code for i in result.issues].count(HOLIDAY_CATEGORY_UNKNOWN) == asked
