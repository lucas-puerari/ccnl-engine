"""Area Meccanica artigianato, art. 30: the trasferta of the operai.

EBNA print of 2026, PDF pp. 155-161: 36.75 a day, a third for each meal and for the
night; 10% more on the high mountains; the hours of travel past the normal ones "con
una percentuale pari all'85% della normale retribuzione"; ten days of illness at
most; none to those hired for the lines, who have 30% of the minimum.

Level 4 in March 2026: an hour is 9.954566.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import AbsenceEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")


def _away(**facts: Any) -> TravelAllowanceEvent:  # noqa: ANN401
    fields: dict[str, Any] = {
        "days": 1,
        "outside_municipality": True,
        "meals_lodging": "none",
        "meals": 2,
        "overnight": True,
        "travel_hours": Decimal(0),
    } | facts
    return TravelAllowanceEvent(date(2026, 3, 12), **fields)


@pytest.mark.parametrize(
    ("facts", "paid"),
    [
        ({}, "36.75"),
        ({"meals": 1, "overnight": False}, "12.25"),
        ({"overnight": False}, "24.50"),
        ({"harsh_site": True}, "40.43"),
        ({"travel_hours": Decimal(4)}, "70.60"),
        ({"days": 12, "sick_days": 12}, "367.50"),
    ],
    ids=["day", "a-meal", "two-meals", "mountain", "four-hours-of-travel", "ill"],
)
def test_the_days_away(facts: dict[str, Any], paid: str) -> None:
    """36.75 by thirds; 4 x 9.954566 x 85% = 33.85; ten days of twelve."""
    assert posted(crafts_run(_away(**facts)))["evt0"] == Decimal(paid)


@pytest.mark.parametrize(
    "worker",
    [
        {"category": WorkerCategory.IMPIEGATO},
        {"roles": frozenset({"stesura_linee"})},
    ],
    ids=["impiegato", "lines"],
)
def test_who_has_no_trasferta(worker: dict[str, Any]) -> None:
    """The impiegati have their costs; the men of the lines the 30%."""
    assert posted(crafts_run(_away(), **worker))["evt0"] == 0


def test_the_third_of_the_days_in_hospital() -> None:
    """Point V: a third for fifteen days at most, 5 x 12.25, stated as a meal a day."""
    third = _away(days=5, meals=1, overnight=False)

    assert posted(crafts_run(third))["evt0"] == Decimal("61.25")


def test_an_unpaid_permit_in_a_trasferta() -> None:
    """Point VIII (p. 159): no pay and no trasferta on the day of the permit.

    Two days away of three, 73.50; the day at home, 8 x 9.954566, comes off.
    """
    permit = AbsenceEvent(
        date(2026, 3, 13), Decimal(8), suspends_accrual=False, no_pay_due=True
    )
    found = posted(crafts_run(_away(days=2, meals=2), permit))

    assert (found["evt0"], found["evt1"]) == (Decimal("73.50"), Decimal("79.64"))


def test_the_hours_of_travel_of_a_dental_technician() -> None:
    """Art. 30 bis point 3 (p. 165): 4 x 85% of 1,643.52 / 173, 32.30, and the day."""
    found = posted(crafts_run(_away(travel_hours=Decimal(4)), sector="odontotecnica"))

    assert found["evt0"] == Decimal("36.75") + Decimal("32.30")
