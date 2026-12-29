"""FISM arts. 51, 56 and 61 d) (PDF pp. 38, 39 and 42): the hour of each week.

Art. 51: "per i dipendenti a 37 ore settimanali: retribuzione mensile diviso
160; [...] a 35 ore settimanali: [...] diviso 152; [...] a 32 ore settimanali:
[...] diviso 139".  Art. 56: 37 hours, 32 for the teachers of the scuola
dell'infanzia (level VI), 35 for the educators (level V).  The table of art. 42 is
by level alone: 32 hours are a full time and take the whole pay.

March 2026, two hours of weekday overtime at 1.25 (art. 61 d):

- level V, 1,639.76: 2 x 1.25 x 1,639.76 / 160 = 25.62; at 35 hours, / 152 = 26.97;
- level VI, 1,659.55 at 32 hours: 1,659.55 / 139 = 11.9392, x 2.50 = 29.85; at
  night x 2.80 = 33.43; on a holiday x 3.50 = 41.79; at night on it x 4 = 47.76;
- eight ordinary hours at night at 25%: 8 x 0.25 x 11.9392 = 23.88;
- a teacher on 16 hours of 32 is paid 829.78 and has the same hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("scuole-materne-fism")

_CCNL = "scuole-materne-fism"
_DAY = date(2026, 3, 10)
_HIRED = EmploymentPeriod(date(2024, 1, 1))  # no salario di anzianità


def _hours(week: int | None) -> WeeklyHours | None:
    return None if week is None else WeeklyHours(Decimal(week))


@pytest.mark.parametrize(
    ("level", "week", "amount"),
    [
        ("V", None, "25.62"),
        ("V", 37, "25.62"),
        ("V", 35, "26.97"),
        ("VI", 32, "29.85"),
    ],
    ids=["not-stated", "37-hours", "35-hours", "32-hours"],
)
def test_the_divisor_of_the_week(level: str, week: int | None, amount: str) -> None:
    """160, 152 or 139 by the full-time week."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2)),
        ccnl_id=_CCNL,
        employment_period=_HIRED,
        level_code=level,
        full_time_weekly_hours=_hours(week),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "29.85"),
        (OvertimeKind.NIGHT, "33.43"),
        (OvertimeKind.HOLIDAY, "41.79"),
        (OvertimeKind.NIGHT_HOLIDAY, "47.76"),
    ],
    ids=["weekday", "night", "holiday", "night-holiday"],
)
def test_the_overtime_of_art_61(kind: OvertimeKind, amount: str) -> None:
    """25%, 40%, 75% and 100% on the hour."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2), kind=kind),
        ccnl_id=_CCNL,
        employment_period=_HIRED,
        level_code="VI",
        full_time_weekly_hours=_hours(32),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


def test_the_ordinary_night_hours_of_art_61() -> None:
    """A quarter of the hour of the week."""
    result = commercio_run(
        NightShiftEvent(_DAY, hours=Decimal(8)),
        ccnl_id=_CCNL,
        employment_period=_HIRED,
        level_code="VI",
        full_time_weekly_hours=_hours(32),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("23.88")]


@pytest.mark.parametrize(
    ("hours", "pay"), [(32, "1659.55"), (16, "829.78")], ids=["whole", "half"]
)
def test_the_pay_follows_the_week_of_the_teacher(hours: int, pay: str) -> None:
    """32 hours take the whole table, 16 its half, on the same hour."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(2)),
        ccnl_id=_CCNL,
        employment_period=_HIRED,
        level_code="VI",
        weekly_hours=_hours(hours),
        full_time_weekly_hours=_hours(32),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]
    assert amounts(result, "2026-03-regular_evt0") == [Decimal("29.85")]


def test_a_week_the_article_does_not_name() -> None:
    """No divisor for 30 hours: the hour is not derived."""
    with pytest.raises(MissingRuleError, match="37-hour week"):
        commercio_run(
            OvertimeEvent(_DAY, Decimal(2)),
            ccnl_id=_CCNL,
            employment_period=_HIRED,
            level_code="VI",
            full_time_weekly_hours=_hours(30),
        )
