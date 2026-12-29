"""Signed art. 97(9-10), coordinated PDF pp. 235-236."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "stipendio", "share", "months", "expected"),
    [
        ("QD1", "3743.21", "0.8509", "1.5", "4777.65"),
        ("QD1", "3743.21", "0.8509", "2", "6370.19"),
        ("QD3", "4396.88", "0.89", "4", "15652.89"),
        ("QD3", "4396.88", "0.89", "5", "19566.12"),
    ],
    ids=["solo-near", "solo-far", "family-near", "family-far"],
)
def test_the_employer_stated_quadro_move_lump(
    level: str, stipendio: str, share: str, months: str, expected: str
) -> None:
    """Art. 97(9-10): 1.5/2 alone or 4/5 with family, >100 km higher.

    Next-month QD1 3743.21 x 85.09%; QD3 4396.88 x 89%.
    Caller certifies residence, distance, next-month pay and any personal
    elements; this example contains none. Round once after multiplication.
    """
    lump = (Decimal(stipendio) * Decimal(share) * Decimal(months)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    assert lump == Decimal(expected)
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code=level)
    moved = commercio_run(
        BonusEvent(date(2026, 3, 15), lump),
        ccnl_id="bancari-abi",
        level_code=level,
    )
    assert moved.period_gross - ordinary.period_gross == Decimal(expected)
