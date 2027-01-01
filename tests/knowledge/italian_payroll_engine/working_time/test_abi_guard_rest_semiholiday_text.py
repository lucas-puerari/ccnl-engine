"""Signed coordinated ABI arts. 115(6), 117(12), PDF pp. 273-274, 277."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _addition(event: OvertimeEvent | HolidayWorkEvent, role: str) -> Decimal:
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="1e2A",
        roles=frozenset({role}),
    )
    return sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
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


def test_day_guard_rest_day_stated_as_holiday_work_pays_only_the_premium() -> None:
    """Signed ABI CCNL, arts. 115 c. 3 p. 273 and 117 c. 12 p. 277.

    Eight hours x (EUR 2,479.45 + 34.66) / 204.92 x 30% = EUR 29.44.
    The ordinary hour is recovered with compensatory rest, not paid again.
    """
    event = HolidayWorkEvent(
        date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.REST_DAY
    )
    assert _addition(event, "abi_day_guard") == Decimal("29.44")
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


@pytest.mark.parametrize(("level", "expected"), [("3A1", "35.42"), ("QD3", "57.18")])
def test_a_shift_worker_earns_the_semiholiday_premium_outside_the_unified_area(
    level: str, expected: str
) -> None:
    """Art. 115(6), pp. 273-274: two hours beyond five pay at 130%.

    At 3A1 with two steps, 2 x (2742.34 + 49.54) / 204.92 x 1.30 = 35.42.
    At QD3, 2 x (4396.88 + 109.61) / 204.92 x 1.30 = 57.18, not the
    general free-day EUR 43.98 (without the 30% required for this work).
    """
    result = commercio_run(
        OvertimeEvent(
            date(2026, 12, 24),
            Decimal(2),
            kind=OvertimeKind.HOLIDAY,
            daily_hours_before=Decimal(5),
        ),
        month=12,
        ccnl_id="bancari-abi",
        level_code=level,
        roles=frozenset({"abi_semiholiday_guard"}),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(expected)]
