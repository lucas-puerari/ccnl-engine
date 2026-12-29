"""Ristorazione collettiva: overtime on a holiday and on the rest day.

CCNL of 8 February 2018, art. 126 (PDF p. 99): "maggiorata del 30 per cento se
diurno o 60 per cento se notturno".  Art. 132 (p. 103): 20% for the hours worked
"nelle festività di cui al presente articolo".  Only the two night premiums do
not add up (art. 126 c. 3), so a holiday takes both: 50% and 80%.  The rest day
is no festività and takes 30%.

Level 4, ten hours, August 2026, an hour of 1,652.69 / 172 = 9.608663: x 1.50 =
144.13, x 1.80 = 172.96, x 1.30 = 124.91, x 1.60 = 153.74.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


@pytest.mark.parametrize(
    ("kind", "due"),
    [
        (OvertimeKind.WEEKDAY, "124.91"),
        (OvertimeKind.NIGHT, "153.74"),
        (OvertimeKind.HOLIDAY, "144.13"),
        (OvertimeKind.NIGHT_HOLIDAY, "172.96"),
        (OvertimeKind.REST_DAY, "124.91"),
    ],
    ids=["day", "night", "holiday", "holiday-at-night", "rest-day"],
)
def test_overtime_on_a_holiday_adds_its_20_percent(
    kind: OvertimeKind, due: str
) -> None:
    """Ten hours in August 2026."""
    overtime = OvertimeEvent(date(2026, 8, 15), Decimal(10), kind=kind)
    result = run(
        "regular",
        8,
        ccnl="pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        events=(overtime,),
    )
    assert amount(result, "_evt0") == Decimal(due)
