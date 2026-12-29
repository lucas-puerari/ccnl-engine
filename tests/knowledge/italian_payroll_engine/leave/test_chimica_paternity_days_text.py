"""Chimica: two days more of compulsory paternity leave, paid by the employer.

Renewal of 15 April 2025, art. 32 (PDF p. 38): "Il padre lavoratore ha diritto
di usufruire del congedo di paternità obbligatorio di ulteriori 2 giorni
rispetto a quelli previsti dalle norme di Legge", with pay "fino a raggiungere
il 100% della normale retribuzione globale di fatto".  The renewal runs "dal
1° luglio 2025" (p. 1).  INPS pays the ten days of the law and none of these.

Level D1, March 2026: 2,360.26 + 31.00 = 2,391.26 a month over 175 hours, so
the two days of eight hours are 2,391.26 x 16 / 175 = 218.63, withheld and paid
back.  The ten days of the law: 2,391.26 x 80 / 175 = 1,093.15 withheld.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import PaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_CCNL = "chimica-farmaceutica-federchimica"


def _lines(first: date, count: int) -> dict[str, Decimal]:
    weekdays = [
        day
        for day in (first + timedelta(days=n) for n in range(count * 2))
        if day.weekday() < 5
    ]
    result = run(
        "regular",
        first.month,
        ccnl=_CCNL,
        events=(PaternityLeaveEvent(tuple(weekdays[:count])),),
        employment={"level_code": "D1"},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_the_employer_pays_the_two_days_whole() -> None:
    """Twelve working days: ten of the law, two of the CCNL."""
    lines = _lines(date(2026, 3, 2), 12)

    assert lines["abs"] == Decimal("1093.15")
    assert lines["ownabs"] == lines["own"] == Decimal("218.63")


def test_ten_days_are_of_the_law_alone() -> None:
    """No line of the employer within the ten days."""
    assert set(_lines(date(2026, 3, 2), 10)) == {"abs", "inps"}


def test_a_thirteenth_day_is_refused() -> None:
    """Neither the law nor the CCNL pays it."""
    with pytest.raises(InvalidInputError, match="the 2 the CCNL adds in force"):
        _lines(date(2026, 3, 2), 13)
