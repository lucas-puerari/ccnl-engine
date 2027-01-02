"""Poste arts. 36 and 37 c. IX, pp. 96-97 and 101: ferie and abolished holidays.

Art. 36 c. I: 28 days "in caso di prestazione resa su sei giorni lavorativi";
on five days they "sono divisi per 1,2": 28 / 1.2 = 23.33.  C. II: "un giorno
di ferie in più" at five years of service and one more at ten: 24.33 and 25.33
on five days, 29 and 30 on six.  C. III: 30 days, 25 on a five-day week, for
who was in service on 11 July 2003.  C. V: a twelfth for each month "o frazione
di esso superiore a 15 giorni".  Art. 37 c. IX: "4 giornate di permesso
retribuito all'anno", 4 x 7.2 = 28.80 hours on five days, 4 x 6 = 24 on six.

A month accrues a twelfth of the year: the balance holds it times twelve.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")


def _accrued(hired: date, week_days: int, month: int) -> dict[str, Decimal]:
    result = run(
        "regular",
        month,
        hired=hired,
        ccnl="poste-italiane-k700",
        employment={"level_code": "C", "full_time_week_days": week_days},
    )
    return {b.bucket.value: b.accrued_twelfths for b in result.leave_balances}


@pytest.mark.parametrize(
    ("hired", "week_days", "days"),
    [
        (date(2025, 1, 1), 5, "23.33"),
        (date(2018, 1, 1), 5, "24.33"),
        (date(2015, 1, 1), 5, "25.33"),
        (date(2000, 1, 1), 5, "25"),
        (date(2025, 1, 1), 6, "28"),
        (date(2018, 1, 1), 6, "29"),
        (date(2015, 1, 1), 6, "30"),
        (date(2000, 1, 1), 6, "30"),
    ],
    ids=[
        "new",
        "five-years",
        "ten-years",
        "hired-2000",
        "six-days-new",
        "six-days-five-years",
        "six-days-ten-years",
        "six-days-hired-2000",
    ],
)
def test_the_days_of_a_year(hired: date, week_days: int, days: str) -> None:
    """Art. 36 cc. I-III: the days of a year by service and working week."""
    assert _accrued(hired, week_days, 12)["ferie"] == Decimal(days)


def test_a_hire_on_the_twentieth_starts_from_april() -> None:
    """Art. 36 c. V: twelve days of March give nothing, April a twelfth."""
    hired = date(2026, 3, 20)
    assert _accrued(hired, 5, 3)["ferie"] == Decimal(0)
    assert _accrued(hired, 5, 4)["ferie"] == Decimal("23.33")


@pytest.mark.parametrize(
    ("week_days", "hours"), [(5, "28.80"), (6, "24")], ids=["five-days", "six-days"]
)
def test_the_abolished_holidays(week_days: int, hours: str) -> None:
    """Art. 37 c. IX: four days of 7.2 or of 6 hours."""
    accrued = _accrued(date(2015, 1, 1), week_days, 12)
    assert accrued["ex_festivita"] == Decimal(hours)


@pytest.mark.parametrize(
    ("day_hours", "worked", "days"),
    [("7.2", 3, "13.998"), ("3.6", 5, "23.33")],
    ids=["vertical", "horizontal"],
)
def test_the_days_of_a_part_time_worker(day_hours: str, worked: int, days: str) -> None:
    """Art. 23 c. XIII, p. 68: three days of five, 23.33 x 3 / 5; else whole."""
    hours = (Decimal(day_hours),) * worked + (Decimal(0),) * (7 - worked)
    result = run(
        "regular",
        9,
        hired=date(2025, 1, 1),
        ccnl="poste-italiane-k700",
        employment={
            "level_code": "C",
            "weekly_hours": WeeklyHours(sum(hours, Decimal(0))),
            "full_time_weekly_hours": WeeklyHours(Decimal(36)),
            "work_pattern": WorkPattern(weekday_hours=hours),
        },
    )
    accrued = {b.bucket.value: b.accrued_twelfths for b in result.leave_balances}
    assert accrued["ferie"] == Decimal(days)
