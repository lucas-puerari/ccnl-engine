"""Joint AIOP-ARIS CCNL of 8 October 2020, Arts. 21-22, pp. 23-25."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    LeaveBucket,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import LeaveBalance, WeeklyHours, WorkPattern
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)
_HALF = WeeklyHours(Decimal(18))
_FULL = WeeklyHours(Decimal(36))
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_extra_training_hours_elected_in_cash() -> None:
    """Art. 37 (p. 52): two extra hours without Fund cover add 2 x 1,506.44 / 156."""
    event = TrainingHoursEvent(_DAY, Decimal(2))
    result = commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    (training,) = (i for i in result.decisions if i.capability == "paid_training")
    assert training.amount == Decimal("19.31")
    assert result.period_gross == Decimal("1525.75")


def test_teleworker_requested_overtime_uses_the_ordinary_premium() -> None:
    """Art. 28 (p. 39): two requested daytime hours pay 2 x 1,506.44 / 156 x 1.20."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)
    result = commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    assert result.period_gross == Decimal("1529.62")


def test_ordinary_half_time_salary() -> None:
    """P. 24, 'riproporzionando': 1,506.44 x 18/36 = 753.22 in March."""
    result = commercio_run(
        ccnl_id=_CCNL, level_code="A1", weekly_hours=_HALF, full_time_weekly_hours=_FULL
    )
    assert result.period_gross == Decimal("753.22")


def test_vertical_full_night_shift_gets_the_whole_premium() -> None:
    """P. 24, 'in misura integrale': six hours x 2.74 = 16.44, not 8.22."""
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (6, 6, 6, 0, 0, 0, 0))))
    event = NightShiftEvent(_DAY, hours=Decimal(6))
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="A1",
        work_pattern=pattern,
        weekly_hours=_HALF,
        full_time_weekly_hours=_FULL,
    )
    assert result.period_gross == Decimal("769.66")


@pytest.mark.parametrize(
    ("kind", "hours", "amount", "before", "limit_notice"),
    [
        (
            OvertimeKind.SUPPLEMENTARY,
            2,
            "22.21",
            119,
            "supplementary_annual_limit_passed",
        ),
        (OvertimeKind.ELASTIC_PLACEMENT, 3, "4.35", 0, None),
        (OvertimeKind.ELASTIC_INCREASE, 2, "22.21", 199, "elastic_annual_limit_passed"),
    ],
    ids=["supplementary", "placement", "increase"],
)
def test_part_time_additions(
    kind: OvertimeKind, hours: int, amount: str, before: int, limit_notice: str | None
) -> None:
    """P. 25: 1,506.44 / 156 x hours x 15% for moved hours or 115% for added hours."""
    event = OvertimeEvent(
        _DAY, Decimal(hours), kind=kind, yearly_overtime_hours_before=Decimal(before)
    )
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="A1",
        weekly_hours=_HALF,
        full_time_weekly_hours=_FULL,
    )
    assert result.period_gross == Decimal("753.22") + Decimal(amount)
    if limit_notice is not None:
        assert limit_notice in {issue.code for issue in result.issues}


@pytest.mark.parametrize(
    ("kind", "hours", "pay", "weekly"),
    [
        (OvertimeKind.WEEKDAY, 5, "9.66", 36),
        (OvertimeKind.SUPPLEMENTARY, 2, "2.90", 18),
    ],
    ids=["overtime", "supplementary"],
)
def test_bank_pays_the_full_premium_at_deposit(
    kind: OvertimeKind, hours: int, pay: str, weekly: int
) -> None:
    """P. 23: bank the base hours; premium on five x 20% or two x 15%."""
    event = OvertimeEvent(_DAY, Decimal(hours), kind=kind, banked=True)
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="A1",
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=_FULL,
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal(hours)
    assert result.period_gross == Decimal("1506.44") * weekly / 36 + Decimal(pay)


@pytest.mark.parametrize(("month", "expected"), [(5, []), (6, [Decimal("57.94")])])
def test_june_pays_last_years_unused_bank_at_current_base(
    month: int, expected: list[Decimal]
) -> None:
    """P. 23: only six unused hours from 2025 x 1,506.44 / 156, no repeat premium."""
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(120), Decimal(48)),
            LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal(36), Decimal(0)),
        ),
    )
    result = commercio_run(month=month, ccnl_id=_CCNL, level_code="A1", opening=opening)
    assert amounts(result, "leave_banca_ore") == expected
