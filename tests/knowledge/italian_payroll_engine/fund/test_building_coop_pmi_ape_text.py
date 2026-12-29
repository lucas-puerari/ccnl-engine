"""Building cooperatives and PMI, operai: the A.P.E. contribution of the firm.

Cooperatives: accord of 3 March 2022 (PDF p. 12), 160 hours at the least from 1 October
2024; accord of 8 October 2025, signed by the cooperative associations too: the rate of
each region.  1,964.85 on 173 hours at level 3.

PMI: Art. 29 of the text of 15 April 2025 (PDF p. 64); Confapi Aniem did not sign the
accord: the firm states the amount of its Edilcassa.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import BilateralFundEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP = "edilizia-cooperative-ancpl 3 operaio"
_PMI = "edilizia-pmi-confapi-aniem 3 operaio"


def _charged(result: PeriodResult) -> Decimal:
    items = result.pay_items
    return sum((i.amount for i in items if i.item_id.startswith("ape_")), Decimal(0))


@pytest.mark.parametrize(
    ("province", "hours", "charged"),
    [
        # 1,964.85 x 3.04% and 2.43%
        ("IT-VR", 173, "59.73"),
        ("IT-RM", 173, "47.75"),
        # 120 hours: 1,600.00 x 3.04% to the euro
        ("IT-VR", 120, "49"),
    ],
    ids=["veneto", "lazio", "least"],
)
def test_the_rate_of_the_region(province: str, hours: int, charged: str) -> None:
    """The cooperative pays it, the worker nothing."""
    result = building_payslip(_COOP, hours=hours, province=province)
    assert _charged(result) == Decimal(charged)


def test_the_amount_a_pmi_states() -> None:
    """47.01 to the Edilcassa, a cost of the firm outside the pay."""
    stated = BilateralFundEvent(
        date(2026, 3, 31), Decimal(0), Decimal("47.01"), fund="ape"
    )
    plain = building_payslip(_PMI, hours=173)
    paid = building_payslip(_PMI, hours=173, events=(stated,))
    assert _charged(plain) == 0
    assert paid.period_gross == plain.period_gross
    charged = {i.item_id: i.amount for i in paid.pay_items}
    for item in plain.pay_items:
        charged.pop(item.item_id)
    assert list(charged.values()) == [Decimal(0), Decimal("47.01")]
