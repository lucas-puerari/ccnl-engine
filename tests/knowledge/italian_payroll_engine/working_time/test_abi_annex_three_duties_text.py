"""Signed ABI annex 3, PDF p. 298; arts. 110 and 117, pp. 260, 276."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent, ShiftWorkEvent
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("service", "amount"),
    [
        ("abi_overnight", "18.42"),
        ("abi_watch_extra", "24.52"),
        ("abi_watch_normal", "14.71"),
    ],
    ids=["overnight", "security-extra", "security-normal"],
)
def test_the_unified_area_overnight_duties(service: str, amount: str) -> None:
    """Annex 3 p. 298: 18.42 overnight, 24.52/14.71 security.

    One overnight assignment earns its printed sum, not the general
    EUR 30.68 night shift rate; the employer specifies the kind of duty.
    """
    result = commercio_run(
        NightShiftEvent(date(2026, 3, 10), hours=Decimal(8), shifts=1, service=service),
        ccnl_id="bancari-abi",
        level_code="1e2A",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]


@pytest.mark.parametrize(
    "service", ["abi_overnight", "abi_watch_extra", "abi_watch_normal"]
)
def test_a_night_longer_than_eight_and_a_half_hours_is_not_a_guard_turn(
    service: str,
) -> None:
    """Art. 117(15), p. 277: nine hours cannot earn an eight-and-half-hour turn."""
    with pytest.raises(InvalidInputError, match=r"at most 8\.5 hours per turn"):
        commercio_run(
            NightShiftEvent(
                date(2026, 3, 10), hours=Decimal(9), shifts=1, service=service
            ),
            ccnl_id="bancari-abi",
            level_code="1e2A",
        )


@pytest.mark.parametrize(
    ("level", "service", "amount"),
    [
        ("1e2A", "abi_day_shift", "4.30"),
        ("3A1", "abi_day_shift", "4.30"),
        ("3A1", "abi_late_exit", "3.68"),
        ("1e2A", "abi_saturday_guard", "49.04"),
    ],
    ids=["unified-day", "third-area-day", "late-exit", "saturday-guard"],
)
def test_the_daytime_duty_allowances(level: str, service: str, amount: str) -> None:
    """Annex 3 p. 298: each eligible turn pays its flat listed amount.

    Art. 110(3) p. 260 restricts the EUR 4.30 daytime turn to the
    37-hour rotation. Art. 117 restricts the Saturday guard allowance.
    Eligibility is supplied by the employer through the service code.
    """
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 14),
            hours=Decimal(7),
            shifts=1,
            kind=ShiftKind.DAY,
            service=service,
        ),
        ccnl_id="bancari-abi",
        level_code=level,
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]


def test_a_long_saturday_guard_turn_is_refused() -> None:
    """Art. 117(11), p. 277: nine hours exceed the 8.5-hour guard limit."""
    with pytest.raises(InvalidInputError, match=r"at most 8\.5 hours per turn"):
        commercio_run(
            ShiftWorkEvent(
                date(2026, 3, 14),
                hours=Decimal(9),
                shifts=1,
                kind=ShiftKind.DAY,
                service="abi_saturday_guard",
            ),
            ccnl_id="bancari-abi",
            level_code="1e2A",
        )
