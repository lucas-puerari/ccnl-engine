"""Chimica affini PMI, arts. 17 and 25: the Sunday, the night turn, the hour.

Art. 17, text of 2009 (PDF p. 140): the Sunday with a rest in its place 30%, the
night turn 34%; 6 EUR a night more since 2017 (26 July 2016).  Art. 25 A (pp.
160-161): the hour is a 175th of the minimo, the scatti and the increases of merit.

Level D, 2,267.00 / 175 = 12.9543 an hour, eight hours:

- Sunday: 8 x 12.9543 x 0.30 = 31.09;
- night turn: 8 x 12.9543 x 0.34 + 6 = 41.24;
- with 175.00 of merit an hour is 13.9543: 33.49 and 43.96.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run,
    ccnl="chimica-affini-pmi-unionchimica",
    level="D",
    hired=date(2026, 1, 1),
    roles=frozenset(),
)
_EIGHT = Decimal(8)
_SUNDAY = HolidayWorkEvent(date(2026, 9, 6), hours=_EIGHT, kind=HolidayWorkKind.SUNDAY)
_NIGHT = ShiftWorkEvent(date(2026, 9, 8), hours=_EIGHT, kind=ShiftKind.NIGHT, shifts=1)
_MERIT = IndividualElement("aumento_di_merito", Decimal(175))


@pytest.mark.parametrize(
    ("event", "elements", "amount"),
    [
        (_SUNDAY, (), "31.09"),
        (_SUNDAY, (_MERIT,), "33.49"),
        (_NIGHT, (), "41.24"),
        (_NIGHT, (_MERIT,), "43.96"),
    ],
    ids=["sunday", "sunday-merit", "night-turn", "night-turn-merit"],
)
def test_the_supplement_of_eight_hours(
    event: WorkEvent, elements: tuple[IndividualElement, ...], amount: str
) -> None:
    """The percentage alone: the hours are in the pay of the month."""
    month = run(9, event, elements=elements)

    assert paid(month, "_evt0") == Decimal(amount)
    assert paid(month, "_evt0_hours") == 0
