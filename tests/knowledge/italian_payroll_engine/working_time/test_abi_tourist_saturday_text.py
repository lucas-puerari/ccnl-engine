"""Signed ABI art. 108(8), PDF p. 256 and annex 3, PDF p. 298."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent, ShiftWorkEvent
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_tourist_branch_consultant_working_on_saturday() -> None:
    """One actual Saturday at a tourist branch adds EUR 18.42, not EUR 49.04.

    Annex 3 lists EUR 18.42 for Saturday consultancy in tourist branches;
    art. 108(8) excludes combining it with a shift allowance. The employer
    certifies the tourist-branch duty through the service code.
    """
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 14),
            hours=Decimal(5),
            shifts=1,
            kind=ShiftKind.DAY,
            service="abi_tourist_saturday",
        ),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("18.42")]


def test_saturday_consultancy_cannot_combine_with_late_exit_pay() -> None:
    """Art. 108(8), p. 256 forbids adding Annex 3's 3.68 to 18.42 (22.10)."""
    day = date(2026, 3, 14)
    with pytest.raises(
        InvalidInputError, match="cannot be combined with ABI_LATE_EXIT"
    ):
        commercio_run(
            ShiftWorkEvent(
                day, shifts=1, kind=ShiftKind.DAY, service="abi_tourist_saturday"
            ),
            ShiftWorkEvent(day, shifts=1, kind=ShiftKind.DAY, service="abi_late_exit"),
            ccnl_id="bancari-abi",
            level_code="3A1",
        )


def test_quadro_can_combine_saturday_consultancy_with_night_turn_pay() -> None:
    """Signed ABI CCNL art. 96 cc. 6-7 p. 231 and Annex 3 p. 298.

    One qualifying Saturday plus one short night turn pays
    EUR 18.42 + 30.68 / 2 = EUR 33.76; art. 108 c. 8 p. 256 bars areas only.
    """
    day = date(2026, 3, 14)
    result = commercio_run(
        ShiftWorkEvent(
            day, shifts=1, kind=ShiftKind.DAY, service="abi_tourist_saturday"
        ),
        NightShiftEvent(day, hours=Decimal(2), shifts=1, service="abi_night_short"),
        ccnl_id="bancari-abi",
        level_code="QD1",
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.endswith(("_evt0", "_evt1"))
    ] == [Decimal("18.42"), Decimal("15.34")]


@pytest.mark.parametrize("service", [None, "abi_day_shift"])
def test_one_day_turn_can_only_take_one_day_shift_rate(service: str | None) -> None:
    """Annex 3 p. 298: 1 x 4.30, not 4.30 + 4.30 under two band codes."""
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 14), shifts=1, kind=ShiftKind.DAY, service=service
        ),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("4.30")
    ]
