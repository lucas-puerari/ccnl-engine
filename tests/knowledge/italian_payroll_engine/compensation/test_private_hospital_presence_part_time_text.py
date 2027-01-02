"""AIOP/ARIS Arts. 22, 61 and 65: payment by hours and qualifying days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    StandbyEvent,
)
from italian_payroll_engine.inputs import AnnualAttendance, WeeklyHours, WorkPattern
from italian_payroll_engine.working_time.standby.inputs import StandbyKind
from italian_payroll_engine.working_time.types import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


def _half_time(vertical: bool) -> WorkPattern:
    """Build a regular 18-hour week.

    Returns:
        Six three-hour days or three six-hour days, Monday first.
    """
    return WorkPattern(
        tuple(
            map(Decimal, (6, 6, 6, 0, 0, 0, 0) if vertical else (3, 3, 3, 3, 3, 3, 0))
        )
    )


@pytest.mark.parametrize("vertical", [False, True], ids=["horizontal", "vertical"])
def test_july_award_uses_the_work_pattern(vertical: bool) -> None:
    """258 short days or 129 whole days both earn half of EUR 450."""
    days = 129 if vertical else 258
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        month=7,
        facts=PeriodFacts(
            annual_attendance=AnnualAttendance(worked_days=days - 2, protected_days=2)
        ),
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert amounts(result, "attendance_award") == [Decimal("225.00")]


@pytest.mark.parametrize(
    ("vertical", "expected"),
    [(False, "1033.69"), (True, "1090.44")],
    ids=["horizontal", "vertical"],
)
def test_rotation_ward_and_home_pay_per_actual_day(
    vertical: bool, expected: str
) -> None:
    """D half salary 976.94 plus ten days at (2.06 + 4.13 + 5.16) at half/full rates."""
    # Rotations use the ordinary count; wards and home care have their own.
    roles = frozenset({
        "two_shift_scheduled_operator_a_ds",
        "intensive_or_procedure_eligible",
        "home_care_upper_band",
    })
    facts = PeriodFacts(
        presence_days=10,
        qualifying_presence_days={
            "INTENSIVE_OR_PROCEDURE_DAY": Decimal(10),
            "HOME_CARE_UPPER_DAY": Decimal(10),
        },
    )
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        roles=roles,
        facts=facts,
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.period_gross == Decimal(expected)


@pytest.mark.parametrize(
    "role",
    [
        "three_shift_diagnosis_care_rehab_specialized_auxiliary",
        "three_shift_diagnosis_care_rehab_health_technical_b_c_d_ds",
    ],
    ids=["auxiliary", "health-technical"],
)
def test_three_shift_rotation_pays_each_day_of_service(role: str) -> None:
    """Art. 61(c) 1: D, 1,953.87 plus 20 days at 4.50 = 2,043.87."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        roles=frozenset({role}),
        facts=PeriodFacts(presence_days=20),
    )
    assert result.period_gross == Decimal("2043.87")


@pytest.mark.parametrize(
    ("kind", "day"),
    [
        (HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, 6),
        (HolidayWorkKind.HOLIDAY, 6),
        (HolidayWorkKind.SUNDAY, 12),
    ],
    ids=["with-rest", "without-rest", "sunday"],
)
@pytest.mark.parametrize(
    ("vertical", "service", "hours", "expected"),
    [
        pytest.param(False, "over_half_shift", 3, "8.91", id="horizontal-over"),
        pytest.param(False, "half_shift_or_less", 2, "4.46", id="horizontal-half"),
        pytest.param(True, "over_half_shift", 4, "17.82", id="vertical-over"),
        pytest.param(True, "half_shift_or_less", 3, "8.91", id="vertical-half"),
    ],
)
def test_holiday_turn_uses_the_worked_day_hours_share(
    kind: HolidayWorkKind,
    day: int,
    vertical: bool,
    service: str,
    hours: int,
    expected: str,
) -> None:
    """Arts. 22 and 61(b): 17.82 / 2 = 8.91; 8.91 / 2 rounds to 4.46."""
    holiday = date(2026, 4, day)
    turn = HolidayWorkEvent(
        holiday, kind=kind, shifts=1, hours=Decimal(hours), service=service
    )
    night = NightShiftEvent(holiday, hours=Decimal(2))
    result = commercio_run(
        turn,
        night,
        ccnl_id=_CCNL,
        level_code="D",
        month=4,
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [d.amount for d in result.decisions if d.capability == "holiday_work"] == [
        Decimal(expected)
    ]
    assert [d.amount for d in result.decisions if d.capability == "night_work"] == [
        Decimal("5.48")
    ]


@pytest.mark.parametrize(
    ("vertical", "full_turn", "short_turn"),
    [(False, "10.85", "5.96"), (True, "21.69", "11.93")],
    ids=["horizontal", "vertical"],
)
def test_standby_turn_uses_the_worked_day_hours_share(
    vertical: bool, full_turn: str, short_turn: str
) -> None:
    """Art. 60: 21.69 per 12 h; 6 h at 110% give 11.9295 before Art. 22."""
    result = commercio_run(
        StandbyEvent(date(2026, 4, 6), StandbyKind.HOURS, Decimal(12)),
        StandbyEvent(date(2026, 4, 7), StandbyKind.HOURS, Decimal(6)),
        ccnl_id=_CCNL,
        level_code="D",
        month=4,
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [d.amount for d in result.decisions if d.capability == "standby"] == [
        Decimal(full_turn),
        Decimal(short_turn),
    ]
