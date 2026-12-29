"""Art. 117(13-16), signed coordinated PDF p. 277; annex 3 p. 298."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("service", "amount"),
    [
        ("abi_overnight", "18.42"),
        ("abi_watch_extra", "24.52"),
        ("abi_watch_normal", "14.71"),
    ],
)
def test_a_substitute_guard_is_paid_the_actual_night_duty(
    service: str, amount: str
) -> None:
    """The per-night amounts are 18.42, 24.52 and 14.71, respectively.

    At art. 117(13-16), a temporary substitute performs the same duty;
    annex 3 pays the duty, not a second or generic night-shift allowance.
    The employer certifies the substitution and duty through service.
    """
    result = commercio_run(
        NightShiftEvent(date(2026, 3, 10), hours=Decimal(8), shifts=1, service=service),
        ccnl_id="bancari-abi",
        level_code="1e2A",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]
