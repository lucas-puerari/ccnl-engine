"""Funzioni centrali: night work, overtime and shifts on the monthly hour.

Level Funzionari, March 2026, 2,227.99 a month (CCNL 2025-2027, Table 3);
the hour is the month over 156 (CCNL 2022-2024, art. 29 c. 3).

- art. 21 c. 4: an ordinary night hour of a worker not on shifts adds 20%:
  eight hours 2,227.99 / 156 x 8 x 20% = 22.85;
- CCNL 2016-2018, art. 25 cc. 4-5, kept in force: the overtime hour holds
  the rateo of the 13th, 2,227.99 x 13 / 12 / 156 = 15.472153, plus 15% by
  day: four hours 71.17;
- CCNL 2025-2027, art. 28 c. 5 lett. a: a rotating day shift adds 10% of the
  hour without the rateo: eight hours 11.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("funzioni-centrali-aran")

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "22.85"),
        (OvertimeEvent(_DAY, Decimal(4)), "71.17"),
        (ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY), "11.43"),
    ],
    ids=["night", "overtime", "day_shift"],
)
def test_the_supplement_of_one_event(event: WorkEvent, amount: str) -> None:
    """What the event adds to the gross of the month."""
    plain, worked = (
        regular_period(
            ccnl_id="funzioni-centrali-aran",
            level_code="FUNZIONARI",
            month=3,
            events=events,
        )
        for events in ((), (event,))
    )
    assert worked.period_gross - plain.period_gross == Decimal(amount)
