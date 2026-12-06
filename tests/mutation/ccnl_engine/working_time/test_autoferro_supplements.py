"""Hand oracle: the time supplements of the Autoferrotranvieri, March 2026.

Parametro 140, new hire: retribuzione tabellare 1,597.65 and EDR 2024 32.00,
retribuzione normale 1,629.65 (CCNL 27 novembre 2000 art. 3).  Hourly quota:
monthly over 30 x 39 / 6 = 195 (CCNL 23 luglio 1976 art. 15).  Art. 11 of
the CCNL 12 marzo 1980: overtime 10%, festivo 20%, night 10% in rotating
shifts and 15% outside, cumulable, on the hourly quota increased by the
ratei of the 13th and 14th months (x 14/12).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.fact.inputs import WeeklyHours
from ccnl_engine.event.facade import HolidayWorkEvent, HolidayWorkKind, OvertimeEvent
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.event_kinds import OvertimeKind
from ccnl_engine.working_time.inputs import NightShiftEvent, ShiftKind, ShiftWorkEvent

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationDecision

_MONTHLY = Decimal("1629.65")
_RATEI = Decimal(14) / Decimal(12)


def _run(*events: object, week: Decimal | None = None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(80)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="autoferrotranvieri-internavigatori",
            level_code="140",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            full_time_weekly_hours=None if week is None else WeeklyHours(week),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amount(result: PeriodResult, capability: str) -> Decimal:
    reason = (
        "ccnl_hourly_rate_derived"
        if capability == "overtime"
        else "ccnl_supplement_applied"
    )
    found: list[CalculationDecision] = [
        d
        for d in result.decisions
        if d.capability == capability and d.reason_code == reason
    ]
    (decision,) = found
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("kind", "shift", "rate"),
    [
        (OvertimeKind.WEEKDAY, False, Decimal("1.10")),
        (OvertimeKind.NIGHT, True, Decimal("1.20")),
        (OvertimeKind.NIGHT, False, Decimal("1.25")),
        (OvertimeKind.HOLIDAY, False, Decimal("1.30")),
        (OvertimeKind.REST_DAY, False, Decimal("1.30")),
        (OvertimeKind.NIGHT_HOLIDAY, True, Decimal("1.40")),
        (OvertimeKind.NIGHT_HOLIDAY, False, Decimal("1.45")),
    ],
)
def test_overtime_cumulates_on_the_hour_with_the_ratei(
    kind: OvertimeKind, shift: bool, rate: Decimal
) -> None:
    """4 hours at the hourly quota x 14/12, with the cumulated maggiorazioni."""
    event = OvertimeEvent(
        date(2026, 3, 10), Decimal(4), kind=kind, in_periodic_shift=shift
    )
    expected = money(Decimal(4) * _MONTHLY * _RATEI / Decimal(195) * rate)

    assert _amount(_run(event), "overtime") == expected


def test_night_hours_take_fifteen_outside_and_ten_in_rotating_shifts() -> None:
    """6 ordinary night hours: 15% outside shifts, 10% in a rotating shift."""
    hourly = _MONTHLY / Decimal(195)
    night = _run(NightShiftEvent(date(2026, 3, 10), hours=Decimal(6)))
    shift = _run(
        ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(6), kind=ShiftKind.NIGHT)
    )

    assert _amount(night, "night_work") == money(Decimal(6) * hourly * Decimal("0.175"))
    assert _amount(shift, "shift_work") == money(
        Decimal(6) * hourly * Decimal("0.1166667")
    )


@pytest.mark.parametrize(
    ("kind", "rate"),
    [
        (HolidayWorkKind.HOLIDAY, Decimal("0.2333333")),
        (HolidayWorkKind.REST_DAY, Decimal("0.2333333")),
    ],
)
def test_holiday_and_rest_day_work_take_twenty(
    kind: HolidayWorkKind, rate: Decimal
) -> None:
    """8 hours at 20% of the hourly quota with the ratei."""
    result = _run(HolidayWorkEvent(date(2026, 3, 19), hours=Decimal(8), kind=kind))

    assert _amount(result, "holiday_work") == money(
        Decimal(8) * _MONTHLY / Decimal(195) * rate
    )


def test_a_company_week_of_37_hours_divides_by_185() -> None:
    """Art. 15: 30 x 37 / 6 = 185."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(4))
    expected = money(Decimal(4) * _MONTHLY * _RATEI / Decimal(185) * Decimal("1.10"))

    assert _amount(_run(event, week=Decimal(37)), "overtime") == expected
