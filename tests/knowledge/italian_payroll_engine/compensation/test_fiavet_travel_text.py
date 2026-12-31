"""Fiavet signed 2019, arts. 184-185, pp. 71-72, unchanged by renewal.

March 2026 level 4, EUR 1640.69. Art. 184: "un ventiseiesimo della
retribuzione mensile" times 15%, 10%, or 20%; only trips over six hours.
Art. 185: "una mensilità della normale retribuzione" or 50% without a
qualifying family. Actual expenses are distinct from these allowances.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.pay_item.models import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _allowance(event: TravelAllowanceEvent) -> Decimal:
    result = run("regular", 3, ccnl=_AGREEMENT, events=(event,))
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, TravelAllowanceItem)
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("hours", "habitual", "abroad", "expected"),
    [
        (24, False, False, "9.47"),
        (23, False, False, "6.31"),
        (6, False, False, "0"),
        (24, True, False, "6.31"),
        (7, True, False, "6.31"),
        (24, False, True, "12.62"),
        (7, False, True, "12.62"),
        (24, True, True, "12.62"),
        (7, True, True, "12.62"),
        (6, True, True, "0"),
    ],
    ids=[
        "full",
        "partial",
        "six-hours",
        "habitual-full",
        "habitual-partial",
        "abroad-full",
        "abroad-partial",
        "abroad-habitual-full",
        "abroad-habitual-partial",
        "abroad-six-hours",
    ],
)
def test_mission_allowance(
    hours: int, habitual: bool, abroad: bool, expected: str
) -> None:
    """1640.69 / 26 x 15% = 9.47; x 10% = 6.31; x 20% = 12.62."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
        hours_away=Decimal(hours),
        habitual_travel=habitual,
        abroad=abroad,
    )
    assert _allowance(event) == Decimal(expected)


@pytest.mark.parametrize(
    ("dependants", "expected"), [(1, "1640.69"), (0, "820.35")], ids=["family", "alone"]
)
def test_residence_transfer_allowance(dependants: int, expected: str) -> None:
    """With qualifying dependants: 1640.69; otherwise 1640.69 x 50% = 820.35."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
        relocation=True,
        dependants=dependants,
    )
    assert _allowance(event) == Decimal(expected)
