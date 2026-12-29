"""AIA art. 15, the overtime rates (signed CCNL of 14 November 2023, p. 21).

"Il lavoro straordinario viene retribuito con le seguenti percentuali di
maggiorazione della retribuzione: diurno - 30%, festivo - 50%, notturno -
50%, festivo notturno - 70%", on the monthly pay over the average monthly
hours (38 a week: 164.67).

Level 2/3, March 2026, 1,895.67 a month: 11.5119 an hour, 46.0477 for four
hours; 30% 59.86, 50% 69.07, 70% 78.28.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("organizzazioni-allevatori-aia")


def _paid(kind: OvertimeKind) -> list[Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="organizzazioni-allevatori-aia",
            level_code="2/3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(date(2026, 3, 12), Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.WEEKDAY, "59.86"),
        (OvertimeKind.NIGHT, "69.07"),
        (OvertimeKind.HOLIDAY, "69.07"),
        (OvertimeKind.NIGHT_HOLIDAY, "78.28"),
    ],
    ids=["day-30", "night-50", "holiday-50", "night-holiday-70"],
)
def test_four_overtime_hours_at_the_rate_of_their_kind(
    kind: OvertimeKind, paid: str
) -> None:
    """Four hours at 11.5119 with the rate of art. 15."""
    assert _paid(kind) == [Decimal(paid)]
