"""Distribuzione cooperativa: permits by week, study permits, flexible weeks.

Allegato 13 (CNEL 92765, pp. 157-158): 104 hours a year, 32 left at 38 and a half
hours and 8 at 38, with 16 more in the firms of over 15 staff that "non sono
assorbibili".  Art. 147 (CNEL 183889, pp. 59-60): the small firms 60 hours, 66
from April 2025, 72 from April 2026.  Art. 118 c. 2, p. 77 of 92765: 45 minutes
for each week beyond the normal one.  Arts. 141 and 142, pp. 84-85: five exams a
year with the two days before, 150 hours in three years.

Workers hired before 22 December 2011 (art. 61 C: no reduced permits).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    FlexibilityWeekEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import CCNL, run

pytestmark = pytest.mark.census(CCNL)

_OLD = date(2005, 1, 1)


def _week(hours: str) -> dict[str, WeeklyHours]:
    return {"full_time_weekly_hours": WeeklyHours(Decimal(hours))}


@pytest.mark.parametrize(
    ("week", "hours"), [("38", 24), ("38.5", 48), ("39", 104), ("40", 104)]
)
def test_the_permits_left_by_the_week(week: str, hours: int) -> None:
    """8 + 16, 32 + 16; the balance of a month holds twelfths of the year."""
    balances = run(1, hired=_OLD, employment=_week(week)).leave_balances

    assert (
        sum(
            b.accrued_twelfths
            for b in balances
            if b.bucket in {LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA}
        )
        == hours
    )


@pytest.mark.parametrize(("month", "hours"), [(3, 66), (4, 72)])
def test_the_permits_of_a_small_firm(month: int, hours: int) -> None:
    """The 60 hours are 32 of the abolished holidays and 28; then 6 and 6 more."""
    balances = run(
        month,
        hired=_OLD,
        employment=_week("40"),
        employer={"subsector": "piccola_impresa_minore"},
    ).leave_balances

    assert (
        sum(
            b.accrued_twelfths
            for b in balances
            if b.bucket in {LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA}
        )
        == hours
    )


@pytest.mark.parametrize(
    ("kind", "taken", "last"),
    [
        (StudyPermitKind.RIGHT_TO_STUDY, "hours_taken_before", 149),
        (StudyPermitKind.EXAM_SELECTION, "days_taken_before", 14),
    ],
)
def test_the_last_hour_and_the_last_day_of_study(
    kind: StudyPermitKind, taken: str, last: int
) -> None:
    """Hour 150 and day 15, five exams by three days, are paid; no more."""

    def gross(before: int) -> Decimal:
        count = Decimal(before) if taken == "hours_taken_before" else before
        permit = StudyPermitEvent(
            event_date=date(2026, 3, 10), kind=kind, hours=Decimal(1), **{taken: count}
        )
        return run(3, permit).period_gross

    assert gross(last) == Decimal("1764.02")
    with pytest.raises(InvalidInputError):
        gross(last + 1)


@pytest.mark.parametrize(("worked", "hours"), [(40, "0"), (44, "0.75"), (46, "0")])
def test_a_flexible_week_gives_45_minutes(worked: int, hours: str) -> None:
    """Up to 44 hours; the balance holds twelfths, 0.75 x 12 = 9."""
    result = run(
        3,
        FlexibilityWeekEvent(date(2026, 3, 10), Decimal(worked)),
        employment=_week("40"),
        employer={"flexibility_programme_month": 1},
    )
    credited = sum(
        b.accrued_twelfths
        for b in result.leave_balances
        if b.bucket is LeaveBucket.FLESSIBILITA
    )

    assert Decimal(credited) / 12 == Decimal(hours)
    assert result.period_gross == Decimal("1764.02")
