"""Chimica-farmaceutica: the trasferta and the transfer.

Text of 19 July 2018 (PDF 614506cd0a95).  Art. 19 (pp. 73-74): for each day
of a trasferta over 12 hours 50% of 1/25 of the pay, 35% past a month, 20%
past two or for a frequent one; Lubrificanti e GPL 25, 15 and 10%; "al netto
della cifra di 232,41 euro" without a night away.  D1, 2,420.26: 48.41, 33.89,
19.36, and 0.5 x 2,187.85 / 25 = 43.76.  "Si considera giorno di trasferta anche la
frazione ultima di tempo superiore o pari a 12 ore": the last 12 hours of 60 are a
whole day, 48.41, the last 11 nothing; a trasferta of 12 hours alone nothing.
Lubrificanti D, 2,485.00: 24.85, 14.91, 9.94, and 0.25 x 2,252.59 / 25 = 22.53.

Art. 20 (p. 75): a transfer pays half a month alone, a month with the family.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_DAY = date(2026, 9, 9)


def _daily(result: PeriodResult) -> Decimal:
    (found,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return Decimal(str(found.inputs["daily_amount"]))


@pytest.mark.parametrize(
    ("facts", "general", "lubrificanti"),
    [
        ({}, "48.41", "24.85"),
        ({"mission_over_month": True}, "33.89", "14.91"),
        ({"mission_over_two_months": True}, "19.36", "9.94"),
        ({"habitual_travel": True}, "19.36", "9.94"),
        ({"overnight": False}, "43.76", "22.53"),
    ],
    ids=["first-month", "second-month", "third-month", "frequent", "no-night"],
)
def test_the_trasferta_of_a_day(
    facts: dict[str, Any], general: str, lubrificanti: str
) -> None:
    """The share of the daily pay by sector."""
    event = TravelAllowanceEvent(
        _DAY, 1, True, "both", hours_away=Decimal(20), **{"overnight": True, **facts}
    )

    assert _daily(month(9, events=(event,))) == Decimal(general)
    assert _daily(month(9, "D", "lubrificanti", events=(event,))) == Decimal(
        lubrificanti
    )


@pytest.mark.parametrize(
    ("hours", "whole", "amount"),
    [("12", "60", "48.41"), ("11", "59", "0.00"), ("12", "12", "0.00")],
    ids=["last-12-of-60", "last-11-of-59", "12-alone"],
)
def test_the_last_part_of_a_trasferta(hours: str, whole: str, amount: str) -> None:
    """A whole day from twelve hours, past the first twenty-four."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "both",
        overnight=True,
        hours_away=Decimal(hours),
        mission_hours=Decimal(whole),
    )

    assert _daily(month(9, events=(event,))) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "dependants", "amount"),
    [("D1", 0, "1210.13"), ("D1", 2, "2420.26"), ("A1", 0, "1764.24")],
    ids=["alone", "family", "quadro"],
)
def test_the_allowance_of_a_transfer(level: str, dependants: int, amount: str) -> None:
    """Half a month or a month of pay; the A1 has the EAR of 190 in it."""
    event = TravelAllowanceEvent(
        _DAY, 1, True, "none", relocation=True, dependants=dependants
    )
    result = month(9, level, events=(event,))
    (item,) = (i for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert item.amount == Decimal(amount)
