"""Industria turistica: overtime on a holiday, and in the travel agencies.

Text of 14 November 2016.  Art. 175 (PDF p. 158): overtime at 30% by day and 60%
at night; art. 176 (p. 159): 20% for the hours worked "nelle festività di cui
all'articolo 86".  Only the two night premiums do not add up, so a holiday takes
both: 50% and 80%.  The rest day takes 30%.  Travel agencies, art. 193 (p. 173):
30%, 40% "nei giorni festivi", 50% at night, "non sono cumulabili fra loro".

Level C2, ten hours, 1,706.59 / 172 = 9.922035 an hour: x 1.30 = 128.99, x 1.40 =
138.91, x 1.50 = 148.83, x 1.60 = 158.75, x 1.80 = 178.60.  The travel agencies
have their own table, 1,656.59 in August 2026: 9.631337 an hour, 125.21, 134.84
and 144.47.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")


@pytest.mark.parametrize(
    ("subsector", "kind", "due"),
    [
        (None, OvertimeKind.WEEKDAY, "128.99"),
        (None, OvertimeKind.NIGHT, "158.75"),
        (None, OvertimeKind.HOLIDAY, "148.83"),
        (None, OvertimeKind.NIGHT_HOLIDAY, "178.60"),
        (None, OvertimeKind.REST_DAY, "128.99"),
        ("imprese_viaggi_turismo", OvertimeKind.WEEKDAY, "125.21"),
        ("imprese_viaggi_turismo", OvertimeKind.NIGHT, "144.47"),
        ("imprese_viaggi_turismo", OvertimeKind.HOLIDAY, "134.84"),
        ("imprese_viaggi_turismo", OvertimeKind.NIGHT_HOLIDAY, "144.47"),
        ("imprese_viaggi_turismo", OvertimeKind.REST_DAY, "134.84"),
    ],
    ids=[
        "day",
        "night",
        "holiday",
        "holiday-at-night",
        "rest-day",
        "agency-day",
        "agency-night",
        "agency-holiday",
        "agency-holiday-at-night",
        "agency-rest-day",
    ],
)
def test_the_overtime_of_each_kind_of_day(
    subsector: str | None, kind: OvertimeKind, due: str
) -> None:
    """Ten hours in August 2026."""
    overtime = OvertimeEvent(date(2026, 8, 15), Decimal(10), kind=kind)
    result = run(
        "regular",
        8,
        ccnl="industria-turistica-federturismo",
        events=(overtime,),
        employment={"level_code": "C2"},
        employer={"subsector": subsector},
    )
    assert amount(result, "_evt0") == Decimal(due)
