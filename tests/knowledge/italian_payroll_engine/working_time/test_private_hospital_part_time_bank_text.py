"""Joint AIOP-ARIS CCNL of 8 October 2020, Arts. 21-22, pp. 23-25."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    FlexibilityWeekEvent,
    LeaveBucket,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    LeaveBalance,
    WeeklyHours,
    WorkPattern,
)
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


def test_required_uniform_changing_counts_inside_the_normal_week() -> None:
    """Art. 18(10), p. 21: six shifts of 5h46 + 14min count as 36 hours.

    Those 84 minutes are not straordinario. A separately worked and approved
    extra hour pays 1,506.44 / 156 x 1.20 = 11.59.
    """
    recognised = Decimal(6 * (5 * 60 + 46 + 14)) / Decimal(60)
    facts = PeriodFacts(ordinary_hours_worked=ContributableHours(4 * recognised))
    week = FlexibilityWeekEvent(date(2026, 3, 2), recognised)
    extra = OvertimeEvent(_DAY, Decimal(1), kind=OvertimeKind.WEEKDAY)
    normal = commercio_run(week, ccnl_id=_CCNL, level_code="A1", facts=facts)
    with_extra = commercio_run(week, extra, ccnl_id=_CCNL, level_code="A1", facts=facts)
    (decision,) = (d for d in normal.decisions if d.reason_code == "flexibility_week")
    assert decision.inputs["hours_worked"] == recognised == Decimal(36)
    assert decision.inputs["permit_hours"] == Decimal(0)
    assert normal.paid_gross == Decimal("1506.44")
    assert with_extra.paid_gross == Decimal("1518.03")


def test_programmed_multiweek_hours_are_not_paid_as_overtime() -> None:
    """Art. 18(4) p. 20: 44 and 28 average to 36; March stays at 1,506.44.

    One extra hour not in the programme still pays 1,506.44 / 156 x 1.20.
    """
    high = FlexibilityWeekEvent(
        date(2026, 3, 2), Decimal(44), programme_hours=Decimal(44)
    )
    low = FlexibilityWeekEvent(
        date(2026, 3, 9), Decimal(28), programme_hours=Decimal(44)
    )
    extra = OvertimeEvent(date(2026, 3, 12), Decimal(1), kind=OvertimeKind.WEEKDAY)
    planned = commercio_run(high, low, ccnl_id=_CCNL, level_code="A1")
    with_extra = commercio_run(high, low, extra, ccnl_id=_CCNL, level_code="A1")
    decisions = [d for d in planned.decisions if d.reason_code == "flexibility_week"]
    assert [d.inputs["permit_hours"] for d in decisions] == [Decimal(0)] * 2
    assert planned.period_gross == Decimal("1506.44")
    assert with_extra.period_gross == Decimal("1518.03")


@pytest.mark.parametrize(
    ("grade", "salary", "normal", "excess"),
    [
        ("D3", "2147.12", 36, 8),
        ("D4", "2209.98", 38, 6),
        ("DS3", "2345.38", 36, 8),
        ("DS4", "2418.05", 38, 6),
        ("E", "2410.22", 38, 6),
        ("E1", "2936.33", 38, 6),
        ("E2", "3554.39", 38, 6),
    ],
    ids=["D3", "D4", "DS3", "DS4", "E", "E1", "E2"],
)
def test_four_month_schedule_uses_the_grade_week(
    grade: str, salary: str, normal: int, excess: int
) -> None:
    """The 44-hour scheduled week adds no premium to the Table 1 grade salary."""
    event = FlexibilityWeekEvent(_DAY, Decimal(44), programme_high_months=4)
    result = commercio_run(event, ccnl_id=_CCNL, level_code=grade)
    (decision,) = (d for d in result.decisions if d.reason_code == "flexibility_week")
    assert decision.inputs["normal_weekly_hours"] == Decimal(normal)
    assert decision.inputs["planned_excess_hours"] == Decimal(excess)
    assert result.period_gross == Decimal(salary)


def test_five_high_months_cannot_be_a_payroll_exempt_schedule() -> None:
    """Art. 18(4) limits the high periods, not the length of the annual budget."""
    event = FlexibilityWeekEvent(_DAY, Decimal(44), programme_high_months=5)
    with pytest.raises(InvalidInputError, match="at most 4 months"):
        commercio_run(event, ccnl_id=_CCNL, level_code="D4")


@pytest.mark.parametrize(
    ("day", "prior", "notices"),
    [
        (10, 48, ()),
        (10, 49, ("overtime_annual_limit_passed",)),
        (12, 48, ("vertical_overtime_outside_schedule",)),
    ],
    ids=["day-50", "day-51", "unscheduled"],
)
def test_vertical_overtime_checks_the_workday_and_fifty_hour_limit(
    day: int, prior: int, notices: tuple[str, ...]
) -> None:
    """Art. 22 p. 24: pay 753.22 + 2 x 1,506.44 / 156 x 1.20 = 776.40.

    The employer is warned at 51 cumulative hours or on a day the vertical
    pattern does not work, without withholding earned wages.
    """
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (6, 6, 6, 0, 0, 0, 0))))
    event = OvertimeEvent(
        date(2026, 3, day),
        Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(prior),
    )
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="A1",
        work_pattern=pattern,
        weekly_hours=_HALF,
        full_time_weekly_hours=_FULL,
    )
    checked = {"overtime_annual_limit_passed", "vertical_overtime_outside_schedule"}
    assert checked & {i.code for i in result.issues} == set(notices)
    assert result.period_gross == Decimal("776.40")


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
    ("hours", "days"),
    [((6, 6, 6, 0, 0, 0, 0), "17"), ((3, 3, 3, 3, 3, 3, 0), "34")],
    ids=["vertical", "horizontal"],
)
def test_annual_leave_follows_days_and_not_hours(
    hours: tuple[int, ...], days: str
) -> None:
    """Art. 22 p. 24: 34 x 3/6 / 12 in March, or 34/12 across six days."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        full_time_week_days=6,
        work_pattern=WorkPattern(weekday_hours=tuple(map(Decimal, hours))),
        weekly_hours=_HALF,
        full_time_weekly_hours=_FULL,
    )
    (ferie,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )
    assert round(ferie * 12, 6) == Decimal(days)
    assert result.period_gross == Decimal("753.22")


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


def test_the_june_payment_of_the_bank_stays_out_of_the_tfr() -> None:
    """Art. 73 (p. 99), a declared limit: 57.94 more of gross, the same base."""
    unused = (LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(72), Decimal(0)),)
    paid, without = (
        commercio_run(
            month=6,
            ccnl_id=_CCNL,
            level_code="A1",
            opening=fresh_tax_year(2026, leave_balances=balances),
        )
        for balances in (unused, ())
    )
    bases = [
        decision.inputs["base"]
        for run in (paid, without)
        for decision in run.decisions
        if decision.capability == "tfr"
    ]
    assert paid.period_gross - without.period_gross == Decimal("57.94")
    assert len(bases) == 2
    assert bases[0] == bases[1]
