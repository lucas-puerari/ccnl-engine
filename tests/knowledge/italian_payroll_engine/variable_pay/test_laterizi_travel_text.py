"""Laterizi art. 89, trasferta of the impiegati (CCNL, PDF pp. 79-80).

"a) un'indennità pari al 35% della retribuzione oraria normale calcolata ai
sensi dell'art. 23 per le ore di viaggio effettivamente compiute oltre
l'orario di lavoro contrattuale; b) un'indennità pari al 15% della normale
retribuzione giornaliera nel caso che la missione si protragga oltre le 12
ore"; none within the comune.

Level B, March 2026: minimo 1,649.08, contingenza 521.40, EDR 10.33.  Three
hours of travel: 3 x 35% x 2,170.48 / 174 = 13.10; the day past 12 hours:
2,180.81 x 15% / 26 = 12.58.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("laterizi-industria-f021")
@pytest.mark.parametrize(
    ("hours", "travel", "outside", "amount"),
    [
        ("14", "3", True, "25.68"),
        ("10", "3", True, "13.10"),
        ("14", "0", True, "12.58"),
        ("14", "3", False, "0"),
    ],
    ids=["14h-and-travel", "travel-only", "over-twelve-only", "in-the-comune"],
)
def test_the_hours_of_travel_and_the_long_day(
    hours: str, travel: str, outside: bool, amount: str
) -> None:
    """The two indemnities add up; the comune pays neither."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=1,
        outside_municipality=outside,
        meals_lodging="both",
        hours_away=Decimal(hours),
        travel_hours=Decimal(travel),
    )

    result = regular_period(
        month=3,
        events=(trip,),
        employment=Employment(
            ccnl_id="laterizi-industria-f021",
            level_code="B",
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            seniority=new_hire(2026),
        ),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)
