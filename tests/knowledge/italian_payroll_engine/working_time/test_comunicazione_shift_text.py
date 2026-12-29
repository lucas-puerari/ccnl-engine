"""Area comunicazione: the shifts, the part time and the flexible week.

Signed text of 2018: art. 26 (p. 26) 6% "al 1° e 2° turno. Per il 3° turno la
maggiorazione è del 24%", and 24% on the hours of the second after 22; art. 25
(p. 25) "l'orario per il 3° turno è di 36 ore settimanali a parità di
retribuzione"; art. 60 (p. 52) "In caso di orario settimanale di 36 ore la
retribuzione oraria si ottiene dividendo la retribuzione mensile per 156".

Art. 39 (p. 41): the supplementary hours "con la maggiorazione del 10%", the hours
moved "una maggiorazione retributiva dell'8%".  Art. 30 (p. 28, and the renewal of
2022, p. 8): 10% on the hours past the week, paid back with rest, 20% past the 144th.

Level 4, March 2026: 1,808.56 / 173 = 10.4541, / 156 = 11.5933.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_SINCE_2025 = EmploymentPeriod(date(2025, 1, 1), None)
_DAY = date(2026, 3, 10)


def _paid(event: WorkEvent, category: WorkerCategory, week: int = 40) -> Decimal:
    hours = WeeklyHours(Decimal(week))
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="4",
        category=category,
        employment_period=_SINCE_2025,
        weekly_hours=hours,
        full_time_weekly_hours=hours,
    )
    return sum(amounts(result, "2026-03-regular_evt0"), Decimal(0))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("kind", "service", "hours", "paid"),
    [
        (ShiftKind.DAY, None, 8, "5.02"),
        (ShiftKind.NIGHT, None, 8, "22.26"),
        (ShiftKind.NIGHT, "secondo_turno_dopo_22", 2, "5.02"),
    ],
    ids=["first-and-second", "third", "second-after-22"],
)
def test_the_shifts(
    kind: ShiftKind,
    service: str | None,
    hours: int,
    paid: str,
    category: WorkerCategory,
) -> None:
    """8 x 10.4541 x 6%, 8 x 11.5933 x 24%, 2 x 10.4541 x 24%."""
    event = ShiftWorkEvent(
        _DAY, hours=Decimal(hours), kind=kind, service=service, regular=True
    )

    assert _paid(event, category) == Decimal(paid)


@pytest.mark.parametrize(
    ("week", "paid"), [(40, "141.13"), (36, "156.51")], ids=["173", "156"]
)
def test_every_hour_of_a_week_of_36(week: int, paid: str) -> None:
    """Ten hours at 35%: 10 x 10.4541 x 1.35 and 10 x 11.5933 x 1.35."""
    event = OvertimeEvent(_DAY, hours=Decimal(10), kind=OvertimeKind.WEEKDAY)

    assert _paid(event, WorkerCategory.OPERAIO, week) == Decimal(paid)


_THIRD: dict[str, tuple[WorkEvent, str]] = {
    "day": (OvertimeEvent(_DAY, Decimal(10), third_shift_week=True), "156.51"),
    "night": (
        OvertimeEvent(
            _DAY, Decimal(10), kind=OvertimeKind.NIGHT, third_shift_week=True
        ),
        "168.10",
    ),
    "holiday": (
        OvertimeEvent(
            _DAY, Decimal(10), kind=OvertimeKind.HOLIDAY, third_shift_week=True
        ),
        "173.90",
    ),
    "night-holiday": (
        OvertimeEvent(
            _DAY, Decimal(10), kind=OvertimeKind.NIGHT_HOLIDAY, third_shift_week=True
        ),
        "191.29",
    ),
    "flexible-week": (
        OvertimeEvent(
            _DAY,
            Decimal(10),
            kind=OvertimeKind.MULTIWEEK,
            multiweek_hours_before=Decimal(0),
            third_shift_week=True,
        ),
        "11.59",
    ),
    "supplementary": (
        OvertimeEvent(
            _DAY, Decimal(10), kind=OvertimeKind.SUPPLEMENTARY, third_shift_week=True
        ),
        "127.53",
    ),
    "holiday-worked": (
        HolidayWorkEvent(_DAY, hours=Decimal(8), third_shift_week=True),
        "134.49",
    ),
    "sunday-worked": (
        HolidayWorkEvent(
            _DAY,
            hours=Decimal(8),
            kind=HolidayWorkKind.SUNDAY,
            third_shift_week=True,
        ),
        "9.27",
    ),
    "night-worked": (
        NightShiftEvent(_DAY, hours=Decimal(8), third_shift_week=True),
        "37.10",
    ),
}


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(("event", "paid"), _THIRD.values(), ids=_THIRD)
def test_the_hours_of_who_rotates_in_the_week_of_the_third_shift(
    event: WorkEvent, paid: str, category: WorkerCategory
) -> None:
    """11.5933 an hour: x 10 at 1.35, 1.45, 1.50, 1.65, 0.10 and 1.10, x 8 at 1.45.

    The Sunday with another rest and the night in the pay of the month: 8 x 11.5933
    at 10% and at 40%.
    """
    assert _paid(event, category) == Decimal(paid)


@pytest.mark.parametrize(
    ("third", "paid", "asked"),
    [(True, "159.79", False), (False, "144.09", False), (None, "144.09", True)],
    ids=["third-shift", "another-shift", "not-stated"],
)
def test_ten_hours_with_three_increments(
    third: bool | None, paid: str, asked: bool
) -> None:
    """1,846.51 a month: 10 x 1.35 over 156 and over 173, asked when not stated."""
    result = commercio_run(
        OvertimeEvent(
            _DAY, Decimal(10), in_periodic_shift=True, third_shift_week=third
        ),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2019, 6, 1), None),
        seniority=SeniorityFact(
            months=80, as_of=date(2026, 3, 1), source=SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]
    codes = [i.code for i in result.issues]
    assert ("third_shift_week_unknown" in codes) is asked
    assert "overtime_tier_exception_not_checked" not in codes


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.SUPPLEMENTARY, "115.00"),
        (OvertimeKind.ELASTIC_PLACEMENT, "8.36"),
        (OvertimeKind.ELASTIC_INCREASE, "115.00"),
    ],
)
def test_the_hours_of_a_part_timer(kind: OvertimeKind, paid: str) -> None:
    """Ten hours: 10 x 10.4541 x 1.10, and 8% of hours already in the pay.

    Art. 39 prints no premium for the hours a clause adds: the 10% again.
    """
    result = commercio_run(
        OvertimeEvent(_DAY, hours=Decimal(10), kind=kind),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("before", "paid"), [(0, "10.45"), (140, "16.73"), (144, "20.91")]
)
def test_the_hours_past_the_week_paid_back_with_rest(before: int, paid: str) -> None:
    """Ten hours: 10%, four of them at 10% and six at 20%, 20%."""
    event = OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=OvertimeKind.MULTIWEEK,
        multiweek_hours_before=Decimal(before),
    )

    assert _paid(event, WorkerCategory.OPERAIO) == Decimal(paid)
