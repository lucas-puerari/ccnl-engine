"""Autorimesse e autonoleggio: overtime, and the pay it is measured on.

Text of 2025-2027.  Art. 21 (PDF p. 47): 25% by day, 50% at night, 65% festivo and
75% festivo at night "sulla retribuzione individuale"; festivo is the holiday, the
Sunday and the rest day.  Art. 40 (PDF p. 87): that pay holds contingenza, E.D.R.
and E.A.R. with the minimo and the seniority, over 173.

Level B2: 1,770.48 + 522.46 + 10.33 + 3.52 = 2,306.79; / 173 = 13.334046 an hour:
ten hours x 1.25 = 166.68, x 1.50 = 200.01, x 1.65 = 220.01, x 1.75 = 233.35.
Eight ordinary hours: 106.67, 50% of them on a holiday = 53.34, 25% at night = 26.67.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.ccnl_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("autorimesse-ic35")


@pytest.mark.parametrize(
    ("kind", "due"),
    [
        (OvertimeKind.WEEKDAY, "166.68"),
        (OvertimeKind.NIGHT, "200.01"),
        (OvertimeKind.HOLIDAY, "220.01"),
        (OvertimeKind.NIGHT_HOLIDAY, "233.35"),
        (OvertimeKind.SUNDAY, "220.01"),
        (OvertimeKind.NIGHT_SUNDAY, "233.35"),
        (OvertimeKind.REST_DAY, "220.01"),
    ],
    ids=[
        "day",
        "night",
        "holiday",
        "holiday-at-night",
        "sunday",
        "sunday-at-night",
        "rest-day",
    ],
)
def test_the_overtime_of_each_kind_of_day(kind: OvertimeKind, due: str) -> None:
    """Ten hours in November 2026."""
    overtime = OvertimeEvent(date(2026, 11, 8), Decimal(10), kind=kind)
    result = run(
        "regular",
        11,
        ccnl="autorimesse-ic35",
        events=(overtime,),
        employment={"level_code": "B2"},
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
        ccnl="autorimesse-ic35",
        events=events,
        employment={"level_code": "B2"},
    )

    assert amount(result, "_evt0") == Decimal("53.34")
    assert amount(result, "_evt0_hours") == Decimal("106.67")
    assert amount(result, "_evt1") == Decimal("26.67")
