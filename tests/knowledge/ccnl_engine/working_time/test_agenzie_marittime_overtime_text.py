"""Agenzie marittime: overtime on a working day, a holiday and a Sunday.

CCNL 2021-2023, art. 19 (p. 24): "straordinario feriale" 25% by day and 50% at
night, "straordinario festivo" 65% and 75%; festivo is the holiday, the Sunday and
the rest day of who rests on another day.

Level 4: 2,177.70 / 168 = 12.9625 an hour: ten hours x 1.25 = 162.03, x 1.50 =
194.44, x 1.65 = 213.88, x 1.75 = 226.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.ccnl_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("agenzie-marittime-i481")


@pytest.mark.parametrize(
    ("kind", "due"),
    [
        (OvertimeKind.WEEKDAY, "162.03"),
        (OvertimeKind.NIGHT, "194.44"),
        (OvertimeKind.HOLIDAY, "213.88"),
        (OvertimeKind.NIGHT_HOLIDAY, "226.84"),
        (OvertimeKind.SUNDAY, "213.88"),
        (OvertimeKind.NIGHT_SUNDAY, "226.84"),
        (OvertimeKind.REST_DAY, "213.88"),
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
        ccnl="agenzie-marittime-i481",
        events=(overtime,),
        employment={"level_code": "4"},
    )
    assert amount(result, "_evt0") == Decimal(due)
