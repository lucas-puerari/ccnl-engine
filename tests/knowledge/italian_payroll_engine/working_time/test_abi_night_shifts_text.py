"""Signed ABI arts. 96(6-7), 110(6), pp. 231, 260; annex 3 p. 298."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("level", "hours", "service", "amount"),
    [
        ("3A1", "2", "abi_night_short", "15.34"),
        ("3A1", "3", "abi_night_full", "30.68"),
        ("QD2", "2", "abi_night_short", "15.34"),
        ("QD2", "3", "abi_night_full", "30.68"),
    ],
    ids=["area-short", "area-full", "quadro-short", "quadro-full"],
)
def test_the_night_turn_in_its_own_tier(
    level: str, hours: str, service: str, amount: str
) -> None:
    """The signed EUR 30.68 per night is halved through two hours inclusive.

    One two-hour turn pays 30.68 / 2 = 15.34; a three-hour turn
    pays 30.68. The employer states whether the turn is short or full.
    """
    result = commercio_run(
        NightShiftEvent(
            date(2026, 3, 10), hours=Decimal(hours), shifts=1, service=service
        ),
        ccnl_id="bancari-abi",
        level_code=level,
        category=(
            WorkerCategory.QUADRO
            if level.startswith("QD")
            else WorkerCategory.IMPIEGATO
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]
