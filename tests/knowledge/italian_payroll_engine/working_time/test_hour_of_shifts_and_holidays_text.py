"""The hour of overtime for shifts, part-time staff and holiday work.

- Autostrade art. 35, p. 63: the monthly pay over 167, "170 per il personale
  applicato ad attività lavorative in turni"; overtime adds 1/12 of the 13th and
  of the premio annuo, but for the part-time staff (c. 5) the monthly pay alone
  counts.  Level B, March 2026: 2,999.09 a month; four hours at 1.30.
- Anas art. 102 c. 1, p. 147: a holiday hour is "la retribuzione oraria di cui
  all'art. 99, comma 2", with 1/12 of the 13th.  Level B1: 2,602.60 x 13/12 /
  156 = 18.0736; eight hours 144.59, 65% of them 93.98 and 85% 122.90.
- ANIA arts. 105 and 106, p. 78: "la paga oraria, calcolata come indicato"
  in art. 104, a twelfth of the yearly pay over 160.  Level L4: 15.8289; eight
  hours 126.63, 30% of them 37.99.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_DAY = date(2026, 3, 12)
_FULL = Decimal(38)


def _paid(
    ccnl_id: str, level: str, event: WorkEvent, hours: Decimal = _FULL
) -> list[Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            weekly_hours=WeeklyHours(hours),
            full_time_weekly_hours=WeeklyHours(_FULL),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if "_evt0" in i.item_id]


@pytest.mark.census("autostrade-trafori")
@pytest.mark.parametrize(
    ("in_shift", "hours", "pay"),
    [
        pytest.param(None, _FULL, "108.95", id="not-stated"),
        pytest.param(False, _FULL, "108.95", id="off-shifts"),
        pytest.param(True, _FULL, "107.03", id="on-shifts"),
        pytest.param(False, Decimal(19), "93.38", id="part-time"),
        pytest.param(True, Decimal(19), "91.74", id="part-time-on-shifts"),
    ],
)
def test_the_overtime_hour_of_autostrade(
    hours: Decimal, pay: str, *, in_shift: bool | None
) -> None:
    """Four hours of a weekday at 30%."""
    event = OvertimeEvent(_DAY, Decimal(4), in_periodic_shift=in_shift)
    assert _paid("autostrade-trafori", "B", event, hours) == [Decimal(pay)]


@pytest.mark.census("anas")
@pytest.mark.parametrize(
    ("kind", "premium"),
    [
        pytest.param(HolidayWorkKind.HOLIDAY, "93.98", id="day"),
        pytest.param(HolidayWorkKind.NIGHT_HOLIDAY, "122.90", id="night"),
    ],
)
def test_the_holiday_hour_of_anas_holds_the_thirteenth(
    kind: HolidayWorkKind, premium: str
) -> None:
    """Eight ordinary hours of a holiday and their premium."""
    event = HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind)
    assert _paid("anas", "B1", event) == [Decimal(premium), Decimal("144.59")]


@pytest.mark.census("assicurazioni-ania")
@pytest.mark.parametrize(
    ("kind", "pays"),
    [
        pytest.param(HolidayWorkKind.HOLIDAY, ("37.99", "126.63"), id="holiday"),
        pytest.param(HolidayWorkKind.SUNDAY, ("37.99",), id="sunday"),
        pytest.param(HolidayWorkKind.REST_DAY, ("37.99",), id="rest-day"),
    ],
)
def test_the_holiday_hour_of_ania_is_a_twelfth_of_the_year(
    kind: HolidayWorkKind, pays: tuple[str, ...]
) -> None:
    """Eight hours; on the rest day they come back as time off."""
    event = HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind)
    assert _paid("assicurazioni-ania", "L4", event) == [Decimal(p) for p in pays]
