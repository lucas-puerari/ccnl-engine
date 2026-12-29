"""ANINSEI, parte seconda, arts. 19, 27, 33 and 38: the hour of each week.

Art. 27 (PDF pp. 54-55): the month over 165 for the staff on 38 hours, 156 on 36,
147 on 34, 139 on 32, 104 on 24, 78 on 18.  Art. 33 (pp. 58-59) says who has which
week, and gives the teachers on annual hours a conventional month, 99.67 hours for
1,196 a year (23 a week) and 90.91 for 1,091 (21 a week), "ai fini della
determinazione dei vari istituti contrattuali" (pp. 61 and 63).  Level VI has 18
hours alone and level VII 21 alone.  Art. 19 (p. 50): the pay is proportional only
below the week of art. 33, so 24 hours take the whole table of level V.

March 2026, minimo of art. 22 and 35.00 of salario di anzianità (art. 24, hired in
January 2020), two hours of weekday overtime at 1.25 (art. 38):

- IV, 1,526.38: / 165 = 23.13; / 156 = 24.46; / 147 = 25.96; / 99.67 = 38.29;
- II, 1,389.06 / 139 = 24.98; V, 1,624.64 / 104 = 39.05; VII, 1,650.67 / 90.91 = 45.39;
- VI, 1,624.64 / 78 = 20.8287: 52.07; at night 2 x 1.45 = 60.40; on a holiday
  2 x 1.50 = 62.49; at night on it 2 x 1.65 = 68.73.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("scuole-private-laiche-aninsei")

_CCNL = "scuole-private-laiche-aninsei"
_DAY = date(2026, 3, 10)


def _hours(week: int | None) -> WeeklyHours | None:
    return None if week is None else WeeklyHours(Decimal(week))


@pytest.mark.parametrize(
    ("level", "week", "amount"),
    [
        ("IV", None, "23.13"),
        ("IV", 38, "23.13"),
        ("IV", 36, "24.46"),
        ("IV", 34, "25.96"),
        ("II", 32, "24.98"),
        ("V", 24, "39.05"),
        ("IV", 23, "38.29"),
        ("VII", 21, "45.39"),
        ("VI", 18, "52.07"),
        ("VII", None, "45.39"),
        ("VI", None, "52.07"),
    ],
    ids=[
        "not-stated",
        "38-hours",
        "36-hours",
        "34-hours",
        "32-hours",
        "24-hours",
        "23-hours",
        "21-hours",
        "18-hours",
        "level-vii",
        "level-vi",
    ],
)
def test_the_divisor_of_the_week(level: str, week: int | None, amount: str) -> None:
    """The month over the hours of the week, or of the level that has one."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2)),
        ccnl_id=_CCNL,
        level_code=level,
        full_time_weekly_hours=_hours(week),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "52.07"),
        (OvertimeKind.NIGHT, "60.40"),
        (OvertimeKind.HOLIDAY, "62.49"),
        (OvertimeKind.NIGHT_HOLIDAY, "68.73"),
    ],
    ids=["weekday", "night", "holiday", "night-holiday"],
)
def test_the_overtime_of_art_38(kind: OvertimeKind, amount: str) -> None:
    """25%, 45%, 50% and 65% on the hour of 18 a week."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2), kind=kind),
        ccnl_id=_CCNL,
        level_code="VI",
        full_time_weekly_hours=_hours(18),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("hours", "pay"), [(24, "1589.64"), (12, "794.82")], ids=["whole", "half"]
)
def test_the_pay_follows_the_week_of_the_teacher(hours: int, pay: str) -> None:
    """24 hours take the whole table of level V, 12 its half, on the same hour."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2)),
        ccnl_id=_CCNL,
        level_code="V",
        weekly_hours=_hours(hours),
        full_time_weekly_hours=_hours(24),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]
    assert amounts(result, "2026-03-regular_evt0") == [Decimal("39.05")]


def test_a_week_the_articles_do_not_name() -> None:
    """No divisor for 30 hours: the hour is not derived."""
    with pytest.raises(MissingRuleError, match="38-hour week"):
        commercio_run(
            OvertimeEvent(_DAY, Decimal(2)),
            ccnl_id=_CCNL,
            level_code="IV",
            full_time_weekly_hours=_hours(30),
        )
