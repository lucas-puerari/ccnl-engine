"""Autorimesse e autonoleggio, arts. 68 and 79: the parental leave.

Art. 68: the leave pays 30%, "elevato al 80% per i primi 30 giorni a carico
aziendale, anche frazionato"; "L'adozione e l'affido sono equiparati".
Art. 79: the administrative staff take it "per multipli di un'ora, e comunque
non inferiore a 2 (due) ore", the hourly amount being the daily pay over the
hours of the day.

Level B2, March 2026, a month paid 3,000.00 with 14 monthly payments: a day
is 3,000 / 30 x 14 / 12 = 116.666667, 30% of it 35.00, the 50% added by the
employer 58.333333.

- a child born in 2020, adopted in 2025: within six years of the entry, the
  law pays 80% by itself: 10 days 933.33, nothing added;
- a child born in 2015, adopted in 2019, past six from the entry: 350.00 and
  583.33 added;
- with 22 of the 30 days used, only 8 are added: 466.67;
- 4 + 4 hours of an 8-hour day: 35.00 and 58.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("autorimesse-ic35")

_BASE = InpsSicknessBase(Decimal(3000), Decimal(0))
_NOTHING = ParentalLeaveTaken(0, 0, 0)


def _paid(event: WorkEvent) -> dict[str, Decimal]:
    result = run(
        "regular",
        3,
        ccnl="autorimesse-ic35",
        events=(event,),
        employment={"level_code": "B2", "category": WorkerCategory.IMPIEGATO},
    )
    return {
        i.kind: i.amount
        for i in result.pay_items
        if i.kind in {"maternity_item", "absence_integration_item"}
    }


@pytest.mark.parametrize(
    ("born", "entry", "used", "inps", "top_up"),
    [
        (date(2020, 1, 1), date(2025, 2, 1), 0, "933.33", None),
        (date(2015, 5, 1), date(2019, 2, 1), 0, "350.00", "583.33"),
        (date(2022, 1, 1), None, 0, "350.00", "583.33"),
        (date(2022, 1, 1), None, 22, "350.00", "466.67"),
    ],
    ids=["adopted_in_six_years", "adopted_past_six_years", "first_days", "22_used"],
)
def test_ten_days_of_leave(
    born: date, entry: date | None, used: int, inps: str, top_up: str | None
) -> None:
    """Art. 68: 80% for the first 30 days, adopted children included."""
    event = ParentalLeaveEvent(
        date(2026, 3, 2),
        date(2026, 3, 11),
        born,
        _NOTHING,
        parental_base_pay=_BASE,
        topped_up_days_before=used,
        entered_family_on=entry,
    )
    paid = _paid(event)
    assert paid["maternity_item"] == Decimal(inps)
    assert paid.get("absence_integration_item") == (
        None if top_up is None else Decimal(top_up)
    )


def test_two_blocks_of_four_hours_are_a_day_of_leave() -> None:
    """Art. 79: hours of the administrative staff, paid as the day they make."""
    event = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal(4)),
            LeaveHours(date(2026, 3, 3), Decimal(4)),
        ),
        date(2022, 6, 1),
        _NOTHING,
        Decimal(8),
        parental_base_pay=_BASE,
        topped_up_days_before=Decimal(0),
        local_hourly_agreement=False,
    )
    assert _paid(event) == {
        "maternity_item": Decimal("35.00"),
        "absence_integration_item": Decimal("58.33"),
    }
