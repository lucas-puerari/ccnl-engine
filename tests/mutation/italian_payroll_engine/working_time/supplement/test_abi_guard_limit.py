"""An ABI guard turn cannot exceed eight and one half hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_eligible_boundary_and_excess_for_one_or_two_turns() -> None:
    """Art. 117(15): 8.5 per turn, so 17 for two but not 17.5."""
    for hours, turns, permitted in [
        (Decimal("8.5"), 1, True),
        (Decimal(9), 1, False),
        (Decimal(17), 2, True),
        (Decimal("17.5"), 2, False),
    ]:
        event = NightShiftEvent(
            date(2026, 3, 10), hours=hours, shifts=turns, service="abi_overnight"
        )
        if permitted:
            result = commercio_run(event, ccnl_id="bancari-abi", level_code="1e2A")
            assert any(
                item.amount == Decimal("18.42") * turns for item in result.pay_items
            )
        else:
            with pytest.raises(InvalidInputError, match=r"at most 8\.5 hours per turn"):
                commercio_run(event, ccnl_id="bancari-abi", level_code="1e2A")
