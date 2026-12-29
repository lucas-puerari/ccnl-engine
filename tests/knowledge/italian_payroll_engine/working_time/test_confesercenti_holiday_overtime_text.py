"""Turismo Confesercenti: overtime on a holiday, and in the travel agencies.

CNEL 246905.  Art. 226 (p. 163): overtime at 30% by day and 60% at night; art.
227: 20% for the hours worked "nelle festività di cui all'art. 134".  Only the
two night premiums do not add up, so a holiday takes both: 50% and 80%.  The
rest day takes 30%.  Travel agencies, art. 394 (pp. 257-258): 30%, 40% "nei
giorni festivi", 50% at night, "non [...] cumulabili fra loro".

Level 4, ten hours, 1,695.69 / 172 = 9.858663 an hour: x 1.30 = 128.16, x 1.50 =
147.88, x 1.60 = 157.74, x 1.80 = 177.46.  The agencies have their own table (art.
159, p. 116): 1,640.69 / 172 = 9.538895, x 1.30 = 124.01, x 1.40 = 133.54, x 1.50
= 143.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("turismo-confesercenti")


@pytest.mark.parametrize(
    ("subsector", "kind", "due"),
    [
        (None, OvertimeKind.WEEKDAY, "128.16"),
        (None, OvertimeKind.NIGHT, "157.74"),
        (None, OvertimeKind.HOLIDAY, "147.88"),
        (None, OvertimeKind.NIGHT_HOLIDAY, "177.46"),
        (None, OvertimeKind.REST_DAY, "128.16"),
        ("agenzie_viaggio", OvertimeKind.WEEKDAY, "124.01"),
        ("agenzie_viaggio", OvertimeKind.NIGHT, "143.08"),
        ("agenzie_viaggio", OvertimeKind.HOLIDAY, "133.54"),
        ("agenzie_viaggio", OvertimeKind.NIGHT_HOLIDAY, "143.08"),
        ("agenzie_viaggio", OvertimeKind.REST_DAY, "133.54"),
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
        ccnl="turismo-confesercenti",
        events=(overtime,),
        employment={"level_code": "4"},
        employer={"subsector": subsector},
    )
    assert amount(result, "_evt0") == Decimal(due)
