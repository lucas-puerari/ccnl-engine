"""Industria turistica: the transfer of residence of the travel firms.

CCNL of 14 November 2016, arts. 197 and 198 (PDF pp. 174-175): the worker with a
family has "un'indennità pari ad una mensilità della normale retribuzione
(esclusi gli assegni familiari)", the others "ridotta al cinquanta per cento".
Level C2 in September 2026: 1,686.59, half 843.30 (843.295); with 100.00 of
individual pay 1,786.59.  Art. 51 c. 7 TUIR leaves half out of the tax, within
1,549.37 a year.  The CCNL does not say
whether the sum is in the TFR: the event does.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.federturismo_cases import amount, items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")


def _move(dependants: int) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 9, 1),
        1,
        True,
        "none",
        relocation=True,
        dependants=dependants,
        tfr_base="none",
    )


@pytest.mark.parametrize(
    ("event", "individual", "expected"),
    [
        (_move(0), (), "843.30"),
        (_move(2), (), "1686.59"),
        (_move(2), (IndividualElement("superminimo", Decimal(100)),), "1786.59"),
    ],
    ids=["alone", "family", "individual-pay"],
)
def test_a_transfer_is_paid_a_month(
    event: TravelAllowanceEvent,
    individual: tuple[IndividualElement, ...],
    expected: str,
) -> None:
    """A month for the head of a family, half for the others."""
    result = run(
        9,
        "imprese_viaggi_turismo",
        events=(event,),
        employment={"individual_elements": individual},
    )
    assert sum(items(result, "_evt0").values()) == Decimal(expected)


@pytest.mark.parametrize(
    ("hours", "abroad", "paid"),
    [("24", False, "9.73"), ("8", False, "6.49"), ("24", True, "12.97")],
    ids=["whole-day", "partial-day", "abroad"],
)
def test_a_day_of_a_mission(hours: str, paid: str, *, abroad: bool) -> None:
    """Art. 196 (p. 174): 15, 10 or 20% of a 26th of 1,686.59, a travel firm."""
    mission = TravelAllowanceEvent(
        date(2026, 9, 10),
        1,
        True,
        "both",
        hours_away=Decimal(hours),
        abroad=abroad,
        tfr_base="none",
    )
    result = run(9, "imprese_viaggi_turismo", events=(mission,))

    assert amount(result, "_evt0") == Decimal(paid)
