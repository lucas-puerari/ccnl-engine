"""Poste art. 40, pp. 106-109: the trasferta, its refunds and the 70 euro.

Letter A c. IV: level F 0.71 euro an hour by day, "Per complessivi 20,26 euro
giornalieri"; levels E to B 0.96 and 27.46.  C. II: nothing for trips "di
durata inferiore a 4 ore".  Letter B c. II, quadri: from ten hours "2% del
minimo tabellare mensile e dell'indennità di contingenza per ogni giorno",
4% abroad (c. IV).  Letter C: meals, lodging and 0.40 euro a kilometre.  Last
paragraph: for more than ten days with overnight stays the worker may choose
"una indennità forfetaria di importo pari a 70 euro giornalieri".

September 2026 (annex 9, p. 177): A1 2,595.47, 2% is 51.91 a day; A2 2,356.36,
4% is 94.25.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")


_TRIP = TravelAllowanceEvent(date(2026, 9, 7), 1, True, "none")


def _paid(level: str, event: TravelAllowanceEvent) -> Decimal:
    result = run(
        "regular",
        9,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": level},
    )
    (item,) = [i for i in result.pay_items if i.kind == "travel_allowance_item"]
    return item.amount


@pytest.mark.parametrize(
    ("level", "days", "hours", "abroad", "paid"),
    [
        ("C", 1, 3, False, "0.00"),
        ("C", 1, 4, False, "3.84"),
        ("C", 1, 8, False, "7.68"),
        ("C", 1, 24, False, "27.46"),
        ("C", 3, 24, False, "82.38"),
        ("F", 1, 8, False, "5.68"),
        ("F", 3, 24, False, "60.78"),
        ("A1", 1, 10, False, "51.91"),
        ("A1", 3, 24, False, "155.73"),
        ("A2", 1, 10, True, "94.25"),
    ],
    ids=[
        "c-three-hours",
        "c-four-hours",
        "c-eight-hours",
        "c-whole-day",
        "c-three-days",
        "f-eight-hours",
        "f-three-days",
        "a1-ten-hours",
        "a1-three-days",
        "a2-abroad",
    ],
)
def test_the_allowance_of_a_trip(
    level: str, days: int, hours: int, *, abroad: bool, paid: str
) -> None:
    """Letters A and B: hours from the fourth, whole days, the 2% and the 4%."""
    trip = replace(_TRIP, days=days, hours_away=Decimal(hours), abroad=abroad)
    assert _paid(level, trip) == Decimal(paid)


@pytest.mark.parametrize(
    ("days", "stated", "paid"),
    [(12, "70.00", "840.00"), (1, "14.98", "14.98")],
    ids=["long_trip", "seventh_day_trip"],
)
def test_a_day_the_caller_states(days: int, stated: str, paid: str) -> None:
    """12 x 70.00; eight hours on the seventh day trip, 7.68 x 1.95 = 14.98."""
    trip = replace(_TRIP, days=days, daily_amount=Decimal(stated))
    assert _paid("C", trip) == Decimal(paid)


@pytest.mark.parametrize(
    ("code", "cost"),
    [
        ("meals", "18.00"),
        ("lodging", "110.00"),
        ("travel", "32.00"),
        ("travelling_staff_hotel", "60.00"),
    ],
    ids=["meals", "lodging", "travel", "travelling_staff_hotel"],
)
def test_a_documented_expense(code: str, cost: str) -> None:
    """Letter C and art. 75 IV, p. 146: the cost within the limits is refunded."""
    refund = DocumentedRefund(code, Decimal(cost), Decimal(cost))
    assert _paid("C", replace(_TRIP, documented_refund=refund)) == Decimal(cost)


def test_the_mileage_of_an_own_car() -> None:
    """Letter C c. III: 100 km x 0.40 = 40.00."""
    trip = replace(_TRIP, mileage_reimbursement=Decimal(40), distance_km=Decimal(100))
    assert _paid("C", trip) == Decimal(40)
