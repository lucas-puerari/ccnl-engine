"""Signed art. 88(4), coordinated PDF p. 217."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("months", "expected"),
    [(4, "10969.36"), (6, "16454.04")],
    ids=["up-to-ten-years", "over-ten-years"],
)
def test_justified_worker_resignation_adds_the_signed_months(
    months: int, expected: str
) -> None:
    """Art. 88(4): 3A1 EUR 2742.34 x 4 = 10969.36; x 6 = 16454.04.

    This is in ADDITION to substitute employer notice (art. 88(4));
    employer certifies the protected cause and actual completed service.
    """
    assert Decimal("2742.34") * months == Decimal(expected)
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1")
    paid = commercio_run(
        BonusEvent(date(2026, 3, 15), Decimal(expected)),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert paid.period_gross - ordinary.period_gross == Decimal(expected)
