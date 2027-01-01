"""Signed ABI arts. 96(6-7), 110(6), pp. 231, 260; annex 3 p. 298."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent, ShiftWorkEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import ShiftKind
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


@pytest.mark.parametrize("legacy_form", [False, True])
def test_a_single_full_night_uses_only_one_allowance_band(*, legacy_form: bool) -> None:
    """Arts. 96(6-7), 110(6), pp. 231, 260 and Annex 3 p. 298.

    One three-hour night earns 1 x EUR 30.68, not 2 x EUR 30.68.
    """
    day = date(2026, 3, 10)
    event = (
        ShiftWorkEvent(
            day,
            hours=Decimal(3),
            shifts=1,
            kind=ShiftKind.NIGHT,
            service="abi_night_full",
        )
        if legacy_form
        else NightShiftEvent(day, hours=Decimal(3), shifts=1, service="abi_night_full")
    )
    result = commercio_run(event, ccnl_id="bancari-abi", level_code="3A1")
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("30.68")
    ]


@pytest.mark.parametrize("level", ["3A1", "QD2"])
def test_short_night_stated_as_shift_work_pays_half_a_turn(level: str) -> None:
    """Signed ABI CCNL arts. 110 c. 6 p. 260, 96 c. 7 p. 231, Annex 3 p. 298.

    At two hours between 22 and 6, one turn pays 1 x EUR 30.68 / 2 = EUR 15.34.
    """
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 10),
            hours=Decimal(2),
            shifts=1,
            kind=ShiftKind.NIGHT,
            service="abi_night_short",
        ),
        ccnl_id="bancari-abi",
        level_code=level,
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("15.34")
    ]


def test_night_shift_work_requires_the_service() -> None:
    """Annex 3 p. 298 and arts. 96 c. 7, 110 c. 6: no default to EUR 30.68."""
    with pytest.raises(
        InvalidInputError, match="abi_night_full, abi_night_short"
    ) as exc:
        commercio_run(
            ShiftWorkEvent(date(2026, 3, 10), shifts=1, kind=ShiftKind.NIGHT),
            ccnl_id="bancari-abi",
            level_code="3A1",
        )
    assert exc.value.field == "ShiftWorkEvent.service"
