"""Funzioni Locali: ordinary night work and the day shift.

- CCNL 2022-2024 art. 26 c. 5: 20% of the hour for ordinary night work out
  of a rotation;
- art. 25 c. 5 lett. a): 10% of the hour for the day shift of a rotation;
- CCNL 2019-2021 art. 74 c. 3: the hour is the monthly pay over 156.

Level OPERATORI_ESPERTI in March 2026, 1,796.60, eight hours:
1,796.60 / 156 x 8 = 92.13, of which 20% is 18.43 and 10% is 9.21.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("funzioni-locali-aran")

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "18.43"),
        (ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY), "9.21"),
    ],
    ids=["night", "day-shift"],
)
def test_eight_hours(event: WorkEvent, amount: str) -> None:
    """The maggiorazione alone, the hours being paid in the month."""
    plain, worked = (
        run(
            "regular",
            3,
            ccnl="funzioni-locali-aran",
            employment={"level_code": "OPERATORI_ESPERTI"},
            events=events,
        )
        for events in ((), (event,))
    )
    added = [
        i.amount
        for i in worked.pay_items
        if i.item_id not in {p.item_id for p in plain.pay_items}
    ]
    assert added == [Decimal(amount)]
