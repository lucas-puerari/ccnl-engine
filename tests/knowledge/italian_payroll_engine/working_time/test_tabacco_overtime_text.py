"""Tabacco (foglia secca): overtime, and the pay it is measured on.

CCNL 2025-2028.  Art. 17 (PDF p. 36): 30% by day, 45% at night, 50% festivo and 55%
festivo at night of the retribuzione oraria; art. 16 (PDF p. 35) counts the Sundays
among the festivi, but art. 17 leaves out that of who rests on another day.
Arts. 24 and 25 (PDF p. 39): minimo, contingenza and seniority over 173, no E.D.R.

Level 3A: 1,524.95 + 515.76 = 2,040.71; / 173 = 11.796012 an hour: ten hours x 1.30
= 153.35, x 1.45 = 171.04, x 1.50 = 176.94, x 1.55 = 182.84.
Eight ordinary hours: 94.37, 45% of them on a holiday = 42.47, 35% at night = 33.03.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("tabacco-apti")


@pytest.mark.parametrize(
    ("kind", "due"),
    [
        (OvertimeKind.WEEKDAY, "153.35"),
        (OvertimeKind.NIGHT, "171.04"),
        (OvertimeKind.HOLIDAY, "176.94"),
        (OvertimeKind.NIGHT_HOLIDAY, "182.84"),
        (OvertimeKind.REST_DAY, "176.94"),
    ],
    ids=[
        "day",
        "night",
        "holiday",
        "holiday-at-night",
        "rest-day",
    ],
)
def test_the_overtime_of_each_kind_of_day(kind: OvertimeKind, due: str) -> None:
    """Ten hours in November 2026."""
    overtime = OvertimeEvent(date(2026, 11, 8), Decimal(10), kind=kind)
    result = run(
        "regular",
        11,
        ccnl="tabacco-apti",
        events=(overtime,),
        employment={"level_code": "3A"},
    )
    assert amount(result, "_evt0") == Decimal(due)


def test_the_ordinary_hours_of_a_holiday_and_of_a_night() -> None:
    """Eight hours each: the maggiorazioni take the same pay."""
    events = (
        HolidayWorkEvent(date(2026, 11, 1), hours=Decimal(8)),
        NightShiftEvent(date(2026, 11, 10), hours=Decimal(8)),
    )
    result = run(
        "regular",
        11,
        ccnl="tabacco-apti",
        events=events,
        employment={"level_code": "3A"},
    )

    assert amount(result, "_evt0") == Decimal("42.47")
    assert amount(result, "_evt0_hours") == Decimal("94.37")
    assert amount(result, "_evt1") == Decimal("33.03")
