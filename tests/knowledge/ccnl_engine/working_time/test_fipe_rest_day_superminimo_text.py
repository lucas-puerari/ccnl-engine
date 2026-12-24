"""FIPE: overtime of the weekly rest day, and the superminimo in the hour.

CCNL of 8 February 2018, page images.  Art. 126 (PDF p. 99): overtime at the
hourly pay "maggiorata del 30 per cento se diurno o 60 per cento se notturno".
Art. 132 c. 1 (p. 103) gives its 20% "nelle festività"; arts. 128-130 (pp.
100-101) name no premium for overtime on the rest day, so it takes 30% or 60%.
Art. 157 c. 1 (p. 116) lists the items of the pay "di norma": a superminimo is
in, by the general criterion.  Art. 130 c. 1 measures the 10% of a Sunday on
"paga base" and "contingenza" alone.

Level 4, August 2026, 1,692.69: ten hours are 98.41, x 1.30 = 127.94 and x 1.60 =
157.46.  With 100 a month more, 1,792.69: 104.23, x 1.30 = 135.49, x 1.60 = 166.76;
eight Sunday hours stay at 1,692.69 / 172 x 8 x 10% = 7.87; an unpaid day is
1,792.69 / 26 = 68.95 in place of 65.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.event.facade import HolidayWorkKind
from ccnl_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    OvertimeEvent,
    OvertimeKind,
)
from ccnl_engine.inputs import IndividualElement, Weekday
from tests.knowledge.ccnl_engine.turismo_cases import run

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent

_REST = date(2026, 8, 10)
_SUNDAY = date(2026, 8, 9)
_TEN = Decimal(10)


def _paid(event: WorkEvent, *, superminimo: bool) -> Decimal:
    element = IndividualElement("superminimo", Decimal(100))
    result = run(
        "regular",
        8,
        ccnl="pubblici-esercizi-fipe-angem",
        events=(event,),
        weekly_rest_day=Weekday.MONDAY,
        employment={"individual_elements": (element,) if superminimo else ()},
    )
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("event", "plain", "raised"),
    [
        (OvertimeEvent(_REST, _TEN, kind=OvertimeKind.REST_DAY), "127.94", "135.49"),
        (OvertimeEvent(_REST, _TEN, kind=OvertimeKind.NIGHT), "157.46", "166.76"),
        (
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            "7.87",
            "7.87",
        ),
        (AbsenceEvent(date(2026, 8, 11), Decimal(8), working_days=1), "65.10", "68.95"),
    ],
    ids=["rest-day", "rest-day-at-night", "ordinary-sunday", "unpaid-day"],
)
def test_the_rest_day_and_the_superminimo(
    event: WorkEvent, plain: str, raised: str
) -> None:
    """The 20% of a holiday is not due; the superminimo is in, but on Sunday."""
    assert _paid(event, superminimo=False) == Decimal(plain)
    assert _paid(event, superminimo=True) == Decimal(raised)
