"""Chimica art. 8 F 2-3 (CCNL 2018, PDF p. 44): the hours paid or rested.

The hours past the weekly average "sono compensate, nel mese di competenza, con
le maggiorazioni retributive previste dall'articolo 9 e [...] con una delle
seguenti opzioni": half paid and half rested, all rested, all paid.  D1, two
hours after 37h45 in September 2026, at 5%: an hour is 2,420.26 / 175 = 13.83.

- paid: 2 x 13.83 x 1.05 = 29.04;
- rested: the premium alone, 1.38;
- half and half: 14.52 and 0.69.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


@pytest.mark.parametrize(
    ("parts", "amount"),
    [
        (((2, False),), "29.04"),
        (((2, True),), "1.38"),
        (((1, False), (1, True)), "15.21"),
    ],
    ids=["paid", "rested", "half"],
)
def test_two_hours_past_the_weekly_average(
    parts: tuple[tuple[int, bool], ...], amount: str
) -> None:
    """The option is of the worker, and the caller states the hours rested."""
    events = tuple(
        OvertimeEvent(
            date(2026, 9, 9),
            Decimal(hours),
            banked=banked,
            weekly_hours_before=Decimal("37.75") + n,
        )
        for n, (hours, banked) in enumerate(parts)
    )

    assert month(9, events=events).period_gross - month(9).period_gross == Decimal(
        amount
    )
