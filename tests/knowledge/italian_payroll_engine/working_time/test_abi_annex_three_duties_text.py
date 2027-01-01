"""Signed ABI annex 3, PDF p. 298; arts. 110 and 117, pp. 260, 276."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, ShiftWorkEvent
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


@pytest.mark.parametrize("level", ["QD1", "QD2", "QD3", "QD4"])
@pytest.mark.parametrize("service", ["abi_day_shift", "abi_late_exit"])
def test_annex_three_day_allowances_exclude_quadri(level: str, service: str) -> None:
    """One claimed turn earns neither EUR 4.30 nor EUR 3.68 for a quadro."""
    with pytest.raises(MissingRuleError, match="no day_shift supplement band"):
        commercio_run(
            ShiftWorkEvent(
                date(2026, 3, 10), shifts=1, kind=ShiftKind.DAY, service=service
            ),
            ccnl_id="bancari-abi",
            level_code=level,
        )


def test_unqualified_day_shift_cannot_pay_a_quadro() -> None:
    """Annex 3 p. 298: 1 x EUR 4.30 for an area employee, EUR 0 for quadri."""
    with pytest.raises(InvalidInputError, match="pays day_shift work by the service"):
        commercio_run(
            ShiftWorkEvent(date(2026, 3, 14), shifts=1, kind=ShiftKind.DAY),
            ccnl_id="bancari-abi",
            level_code="QD3",
        )


def test_mall_branch_after_1915_uses_the_late_exit_band() -> None:
    """Art. 111(9), p. 263: employer certifies Art. 109(3), not a day shift.

    One qualifying mall close at 19:30 earns 1 x EUR 3.68, not EUR 4.30.
    """
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 10), shifts=1, kind=ShiftKind.DAY, service="abi_late_exit"
        ),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("3.68")]


def test_approved_individual_flexibility_does_not_remove_overtime() -> None:
    """Art. 116(2), p. 275: declare actual overtime but no late-exit event.

    One separately payable hour at EUR 10 x 1.25 stays EUR 12.50; the
    scheduling allowance is zero instead of EUR 3.68.
    """
    result = commercio_run(
        OvertimeEvent(date(2026, 3, 10), Decimal(1), Decimal(10), Decimal("1.25")),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("12.50")]


def test_local_flexibility_adopts_the_certified_national_amount() -> None:
    """Art. 28(2), p. 55: the local agreement selects the national rate.

    The employer certifies two eligible days at EUR 3.68, or EUR 7.36.
    """
    result = commercio_run(
        ShiftWorkEvent(date(2026, 3, 10), supplement_amount=Decimal("7.36")),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("7.36")]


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
