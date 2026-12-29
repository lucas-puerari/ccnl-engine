"""Signed coordinated ABI arts. 115(6), 117(12), PDF pp. 273-274, 277."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _addition(event: OvertimeEvent, role: str) -> Decimal:
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="1e2A",
        roles=frozenset({role}),
    )
    return sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    )


def test_day_guard_rest_day_receives_thirty_percent_and_compensatory_rest() -> None:
    """Art. 117(12): 8 x (2479.45 + one EUR 34.66 scatto) / 204.92 x .30 = EUR 29.44.

    This is only the rest-day premium: the worked hours are recovered on
    another weekday, so there is no second ordinary-hour payment.
    """
    event = OvertimeEvent(date(2026, 3, 8), Decimal(8), kind=OvertimeKind.REST_DAY)
    assert _addition(event, "abi_day_guard") == Decimal("29.44")
    # Other unified-area work earns 8 x 2514.11 / 204.92 x 1.25 = 122.69.
    assert _addition(event, "other_unified_area") == Decimal("122.69")


def test_guard_extra_semiholiday_hours_are_paid_at_thirty_percent() -> None:
    """Art. 115(6): after five attended hours, two hours earn EUR 31.90.

    Hand calculation: 2 x (2479.45 + 34.66) / 204.92 x 1.30.

    Christmas Eve is a semiholiday, not a public holiday; the certified
    guardian role selects the exceptional band for those two extra hours.
    """
    event = OvertimeEvent(
        date(2026, 12, 24),
        Decimal(2),
        kind=OvertimeKind.HOLIDAY,
        daily_hours_before=Decimal(5),
    )
    result = commercio_run(
        event,
        month=12,
        ccnl_id="bancari-abi",
        level_code="1e2A",
        roles=frozenset({"abi_semiholiday_guard"}),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal("31.90")
