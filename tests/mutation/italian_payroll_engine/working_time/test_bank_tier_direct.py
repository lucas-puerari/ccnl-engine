"""Direct checks of yearly overtime bank-tier boundaries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import _check_overtime_bank_tier


@pytest.mark.parametrize(
    ("before", "hours", "banked", "message", "field"),
    [
        (
            Decimal(9),
            Decimal(2),
            True,
            "Overtime crosses a bank tier; split the event at the boundary",
            "OvertimeEvent.hours",
        ),
        (
            Decimal(19),
            Decimal(2),
            True,
            "Overtime crosses a bank tier; split the event at the boundary",
            "OvertimeEvent.hours",
        ),
        (
            Decimal(30),
            Decimal(1),
            False,
            "Yearly overtime exceeds the bank and paid-hour ceiling",
            "OvertimeEvent.hours",
        ),
        (
            Decimal(0),
            Decimal(1),
            False,
            "First yearly flexibility hours require compensatory rest",
            "OvertimeEvent.banked",
        ),
        (
            Decimal(20),
            Decimal(1),
            True,
            "Hours past the optional bank tier are payable only in cash",
            "OvertimeEvent.banked",
        ),
    ],
)
def test_bank_tier_rejections(
    before: Decimal, hours: Decimal, banked: bool, message: str, field: str
) -> None:
    """Each tier boundary reports the exact violated input."""
    bands = CCNLOvertimeBands(flex_hours=Decimal(10), cash_after_hours=Decimal(20))
    event = OvertimeEvent(
        date(2026, 3, 10), hours, banked=banked, annual_overtime_hours_before=before
    )
    with pytest.raises(InvalidInputError) as caught:
        _check_overtime_bank_tier(event, bands)
    assert str(caught.value) == message
    assert caught.value.field == field
    assert caught.value.feature == "overtime"


@pytest.mark.parametrize(
    ("before", "banked", "flex", "cash"),
    [
        (9, True, 10, 20),
        (10, False, 10, 20),
        (19, True, 10, 20),
        (29, False, 10, 20),
        (99, False, None, 20),
        (99, False, 10, None),
    ],
)
def test_exact_tier_edges_do_not_cross(
    before: int,
    banked: bool,
    flex: int | None,
    cash: int | None,
) -> None:
    """Reach or start at thresholds, reach the ceiling, and allow partial terms."""
    bands = CCNLOvertimeBands(
        flex_hours=None if flex is None else Decimal(flex),
        cash_after_hours=None if cash is None else Decimal(cash),
    )
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(1),
        banked=banked,
        annual_overtime_hours_before=Decimal(before),
    )
    assert _check_overtime_bank_tier(event, bands) is None
