"""Calzaturiero art. 30 and 34 supplements on level 2, March 2026, eight hours.

Level 2 pays 1751.40 a month; the hour is 1751.40 / 169 on the 39-hour
week and 1751.40 / 156 on the 36-hour week of the 6x6 turns (art. 44).

- night, 35%: 8 x 0.35 x 1751.40 / 169 = 4903.92 / 169 = 29.017 -> 29.02;
- day shift, 1.05%: 8 x 0.0105 x 1751.40 / 169 = 147.1176 / 169 = 0.870 -> 0.87;
- night shift, 30%: 8 x 0.30 x 1751.40 / 169 = 4203.36 / 169 = 24.872 -> 24.87;
- night shift of the 6x6 schedule, 38%: 8 x 0.38 x 1751.40 / 169 =
  5324.256 / 169 = 31.504 -> 31.50; on its own 36-hour week
  5324.256 / 156 = 34.130 -> 34.13.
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
from italian_payroll_engine.event.facade import NightShiftEvent, ShiftWorkEvent
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import Permanent, WeeklyHours
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_DAY = date(2026, 3, 10)
_EIGHT = Decimal(8)
_SIX_BY_SIX = frozenset({"turni_6x6"})


def _amount(
    event: object, kind: str, roles: frozenset[str], week: Decimal | None = None
) -> Decimal:
    hours = (
        {}
        if week is None
        else {
            "weekly_hours": WeeklyHours(week),
            "full_time_weekly_hours": WeeklyHours(week),
        }
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="calzaturiero-assocalzaturifici",
                level_code="2",
                seniority=new_hire(),
                contract_type=Permanent(),
                roles=roles,
                **hours,  # type: ignore[arg-type]
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=(event,)),  # type: ignore[arg-type]
        )
    )
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("event", "roles", "week", "amount"),
    [
        (NightShiftEvent(_DAY, hours=_EIGHT), frozenset(), None, "29.02"),
        (
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.DAY),
            frozenset(),
            None,
            "0.87",
        ),
        (
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT),
            frozenset(),
            None,
            "24.87",
        ),
        (
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT),
            _SIX_BY_SIX,
            None,
            "34.13",
        ),
        (
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT),
            _SIX_BY_SIX,
            Decimal(36),
            "34.13",
        ),
    ],
    ids=["night", "day_shift", "night_shift", "night_6x6", "night_6x6_week_36"],
)
def test_the_supplement_of_the_hours(
    event: object, roles: frozenset[str], week: Decimal | None, amount: str
) -> None:
    """Eight hours at the art. 34 or art. 30 share of the hourly base."""
    assert _amount(event, "night_holiday_shift_earning", roles, week) == Decimal(amount)


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("hours", "before", "roles", "amount"),
    [
        (Decimal(3), Decimal(39), frozenset(), "37.80"),
        (Decimal(6), Decimal(36), _SIX_BY_SIX, "65.40"),
    ],
    ids=["supplementare_then_straordinario", "6x6_plain_then_straordinario"],
)
def test_the_overtime_tiers_of_the_week(
    hours: Decimal, before: Decimal, roles: frozenset[str], amount: str
) -> None:
    """Hourly rate 10.00.

    39-hour week, 3 hours after the 39th: the 40th at 24%, two past the
    legal 40 at 27%: 10 x 1.24 + 2 x 10 x 1.27 = 12.40 + 25.40 = 37.80.
    6x6 worker, 6 hours after the 36th: the 37th to the 40th plain, two at
    27%: 4 x 10 + 2 x 10 x 1.27 = 40.00 + 25.40 = 65.40.
    """
    event = OvertimeEvent(_DAY, hours, Decimal(10), weekly_hours_before=before)

    assert _amount(event, "overtime_earning", roles) == Decimal(amount)
