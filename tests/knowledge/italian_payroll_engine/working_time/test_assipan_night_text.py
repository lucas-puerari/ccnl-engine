"""Panificazione Assipan art. 34 bis (CCNL 2025, PDF p. 54).

"Il lavoro svolto tra le ore 21 e fino alle ore 4, sarà compensato con una
maggiorazione del 50 % sulla retribuzione normale."  Level VI, March 2026:
(1,434.02 + 17.60) / 173 = 8.3909 an hour; 8 hours at 50% = 33.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("panificazione-assipan")
def test_eight_night_hours_add_half_the_hourly_pay() -> None:
    """The supplement alone: the hours themselves are in the monthly pay."""
    result = regular_period(
        ccnl_id="panificazione-assipan",
        level_code="VI",
        month=3,
        events=(NightShiftEvent(date(2026, 3, 10), hours=Decimal(8)),),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal("33.56")
