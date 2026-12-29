"""Payroll examples for signed rubber Arts. 11, 12 and 16, pp. 37, 40, 42."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import Weekday
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
_ID = "gomma-plastica-federazione-gomma-plastica"


def _event_amounts(result: PeriodResult) -> list[Decimal]:
    """Return the rounded event pay items from a calculated period.

    Returns:
        The event pay amounts, each rounded by the payroll run.
    """
    return [item.amount for item in result.pay_items if "_evt" in item.item_id]


def test_discontinuous_normal_schedule_enters_monthly_pay() -> None:
    """Art. 11 c. 5: employer states five ordinary extra hours each week.

    At level I the normal 45-hour schedule adds 5 * 52 / 12 * 1614.73 / 173
    = EUR 202.20 per month, also in the extra month and holiday/leave base.
    """
    normal = Decimal("202.20")
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={
            "level_code": "I",
            "roles": frozenset({"discontinuo_9_ore"}),
            "individual_elements": (
                IndividualElement("normal_discontinuous_hours", normal),
            ),
        },
    )
    assert any(item.amount == normal for item in result.pay_items)
    assert Decimal("1614.73") / 173 * 5 * 52 / 12 > Decimal("202.19")
    extra = run(
        "thirteenth",
        12,
        ccnl=_ID,
        employment={
            "level_code": "I",
            "roles": frozenset({"discontinuo_9_ore"}),
            "individual_elements": (
                IndividualElement("normal_discontinuous_hours", normal),
            ),
        },
    )
    assert any(
        item.amount == normal and "normal_discontinuous_hours" in item.item_id
        for item in extra.pay_items
    )


def test_late_rest_move_is_reported_as_festive_overtime() -> None:
    """Art. 12 c. 3: employer reports late notice and 41st hour as Sunday overtime."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 4),
                Decimal(1),
                kind=OvertimeKind.SUNDAY,
                weekly_hours_before=Decimal(40),
            ),
        ),
    )
    assert _event_amounts(result) == [Decimal("14.00")]
    ordinary = run(
        "regular",
        1,
        ccnl=_ID,
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I"},
        events=(
            HolidayWorkEvent(
                date(2026, 1, 4),
                hours=Decimal(8),
                kind=HolidayWorkKind.HOLIDAY,
            ),
        ),
    )
    assert _event_amounts(ordinary) == [Decimal("37.33"), Decimal("74.67")]


@pytest.mark.parametrize(("before", "expected"), [("40", "14.00"), ("48", "15.87")])
def test_festive_overtime_tiers(before: str, expected: str) -> None:
    """Art. 12 c. 4 n. 3: one hour receives 50% or 70%, not weekday rates."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 6),
                Decimal(1),
                kind=OvertimeKind.HOLIDAY,
                weekly_hours_before=Decimal(before),
            ),
        ),
    )
    assert _event_amounts(result) == [Decimal(expected)]


def test_sunday_with_compensatory_rest() -> None:
    """Art. 12 c. 4 n. 4: eight ordinary hours get a 25% premium."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I"},
        events=(
            HolidayWorkEvent(
                date(2026, 1, 4),
                hours=Decimal(8),
                kind=HolidayWorkKind.SUNDAY,
            ),
        ),
    )
    assert _event_amounts(result) == [Decimal("18.67")]


@pytest.mark.parametrize(
    ("level", "category", "expected"),
    [("I", "operaio", "22.40"), ("C", "impiegato", "50.63")],
)
def test_non_rotating_night_groups(level: str, category: str, expected: str) -> None:
    """Art. 12 c. 4 n. 5: group 3 has 30%, group 1/2 has 50%."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": level, "category": category, "roles": frozenset()},
        events=(NightShiftEvent(date(2026, 1, 8), hours=Decimal(8)),),
    )
    assert _event_amounts(result) == [Decimal(expected)]


def test_holiday_hours_count_toward_weekly_overtime() -> None:
    """Art. 12 clarification: eight paid holiday hours count in the prior 48."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 9),
                Decimal(1),
                kind=OvertimeKind.WEEKDAY,
                weekly_hours_before=Decimal(48),
            ),
        ),
    )
    assert _event_amounts(result) == [Decimal("11.67")]


def test_two_rotating_day_shifts_receive_day_premium() -> None:
    """Art. 12 clarification: two alternating daytime turns earn 4%."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I", "roles": frozenset()},
        events=(
            ShiftWorkEvent(
                date(2026, 1, 8),
                hours=Decimal(8),
                kind=ShiftKind.DAY,
            ),
        ),
    )
    assert _event_amounts(result) == [Decimal("2.99")]


@pytest.mark.parametrize(("days", "taken"), [("5", "5"), ("6", "6")])
def test_split_week_consumes_scheduled_workdays(days: str, taken: str) -> None:
    """Art. 16 c. 2: five-day week takes five; six-day week takes six."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I", "full_time_week_days": int(days)},
        events=(
            LeaveTakenEvent(
                date(2026, 1, 12),
                LeaveBucket.FERIE,
                Decimal(days),
            ),
        ),
    )
    (balance,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )
    assert balance.taken == Decimal(taken)
    assert balance.accrued_twelfths == Decimal(4 * int(days))


def test_six_day_leave_paid_at_six_day_divisor_on_exit() -> None:
    """Art. 16 c. 2: 24/12 minus one taken day pays one day at /25.95."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        ended=date(2026, 1, 31),
        employment={"level_code": "I", "full_time_week_days": 6},
        events=(LeaveTakenEvent(date(2026, 1, 12), LeaveBucket.FERIE, Decimal(1)),),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("leave_ferie_")
    ] == [Decimal("63.38")]
    assert (Decimal("1644.73") / Decimal("21.625") * Decimal(2) / 3).quantize(
        Decimal("0.01")
    ) == Decimal("50.70")


def test_six_day_legacy_cohort_keeps_five_and_a_half_weeks() -> None:
    """Art. 16 c. 2 and transitional rule: 5.5 weeks cost 33 days on six."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        hired=date(1996, 3, 30),
        employment={
            "level_code": "I",
            "roles": frozenset({"gruppi_1_2"}),
            "full_time_week_days": 6,
        },
    )
    (balance,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )
    assert balance.accrued_twelfths == Decimal(33)


def test_holiday_inside_leave_extends_leave_instead_of_consuming_it() -> None:
    """Art. 16 c. 3: employer reports four leave days plus one holiday, not five."""
    result = run(
        "regular",
        1,
        ccnl=_ID,
        employment={"level_code": "I"},
        events=(
            LeaveTakenEvent(
                date(2026, 1, 5),
                LeaveBucket.FERIE,
                Decimal(4),
            ),
        ),
    )
    (balance,) = (
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )
    assert balance.taken == Decimal(4)
    assert Decimal(5) - balance.taken == Decimal(1)


def test_holiday_preserves_one_paid_day_at_exit() -> None:
    """Art. 16 c. 3: a holiday inside leave preserves a day's settlement.

    On 6 April 2026 the holiday interrupts an otherwise five-day leave week.
    Four recorded leave days preserve one at the end of April; the employer
    supplies the schedule and the RSU decision whether to extend or pay.
    """
    opening = None
    for month in (1, 2, 3):
        previous = run(
            "regular",
            month,
            ccnl=_ID,
            employment={"level_code": "I"},
            opening=opening,
        )
        opening = previous.closing_state
    payouts = []
    for days in (5, 4):
        result = run(
            "regular",
            4,
            ccnl=_ID,
            ended=date(2026, 4, 30),
            employment={"level_code": "I"},
            opening=opening,
            events=(
                LeaveTakenEvent(
                    date(2026, 4, 7),
                    LeaveBucket.FERIE,
                    Decimal(days),
                ),
            ),
        )
        payouts.append(
            sum(
                (
                    item.amount
                    for item in result.pay_items
                    if item.item_id.startswith("leave_ferie_")
                ),
                Decimal(0),
            )
        )
    assert payouts[1] - payouts[0] == Decimal("76.06")
