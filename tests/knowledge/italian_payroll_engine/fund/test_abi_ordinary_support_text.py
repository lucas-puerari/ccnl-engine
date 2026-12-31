"""ABI fund art. 10(2) p. 326 and INPS Circular 4/2026 pp. 3-4."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WageSupportEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("wage", "hourly", "advance"),
    [
        ("2592.02", "16", "351.94"),  # Quarter of 1407.77, no fund reduction.
        ("2592.03", "17", "405.66"),  # Quarter of 1622.62 caps the 408.
        ("4097.35", "25", "405.66"),
        ("4097.36", "26", "512.48"),  # Quarter of 2049.90.
        ("1600", "10", "301.31"),  # 40 x 10 x .80 x .9416 beats 240.
        ("2400", "14", "336.00"),  # 336 beats the capped floor of 335.14.
    ],
)
def test_ordinary_support_advances_the_capped_or_more_favourable_amount(
    wage: str, hourly: str, advance: str
) -> None:
    """Advance for 40 of 160 hours and deduct EUR 600 of ordinary pay."""
    claim = WageSupportEvent(
        date(2026, 3, 10),
        Decimal(40),
        Decimal(160),
        Decimal(wage),
        Decimal(hourly),
        Decimal(600),
    )
    result = commercio_run(claim, ccnl_id="bancari-abi", level_code="1e2A")
    plain = commercio_run(ccnl_id="bancari-abi", level_code="1e2A")
    assert [i.amount for i in result.pay_items if i.kind == "maternity_item"] == [
        Decimal(advance)
    ]
    assert result.period_gross - plain.period_gross == Decimal(advance)
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal(600)
    ]
    assert [d.amount for d in result.decisions if d.capability == "wage_support"] == [
        Decimal(advance)
    ]
