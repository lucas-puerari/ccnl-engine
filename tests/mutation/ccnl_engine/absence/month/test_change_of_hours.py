"""Hours of absence in a month whose weekly hours change, by the hour.

CCNL Aziende termali, art. 35: the hours not worked are deducted at the hourly
quota.  Third level, 1,681.94 a month: 9.7037 an hour (over 173.33).  April 2026
has eleven weekdays to the 15th and eleven after it, so half of the month at 20
hours and half at 40 are paid 1,261.46, and a day has four or eight hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.compensation.change.rules import MonthSegment
from ccnl_engine.events import AbsenceEvent, SicknessEpisode, WorkEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

_CCNL = "aziende-termali-federterme"
_HIRED = date(2026, 1, 1)
_FULL, _HALF = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
_SICK = SicknessEpisode("e", date(2026, 4, 2), date(2026, 4, 3))
_NOTICE = "part_time_day_hours_taken_as_even"


def _off(first: int, last: int, hours: int) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 4, first), Decimal(hours), end_date=date(2026, 4, last)
    )


def _deducted(
    before: WeeklyHours, after: WeeklyHours, events: tuple[WorkEvent, ...]
) -> tuple[Decimal, bool]:
    """Return what the absences of April deduct, and whether a notice comes.

    Returns:
        The sum of the absences alone, without a sickness.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 4),
            payment_date=date(2026, 4, 30),
            ccnl_id=_CCNL,
            level_code="3",
            roles=frozenset(),
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            employment_period=EmploymentPeriod(_HIRED, None),
            weekly_hours=after,
            full_time_weekly_hours=_FULL,
            month_segments=(
                MonthSegment(date(2026, 4, 1), "3", before),
                MonthSegment(date(2026, 4, 16), "3", after),
            ),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    absences = [
        d.amount or Decimal(0) for d in result.decisions if d.capability == "absence"
    ]
    return -sum(absences, Decimal(0)), _NOTICE in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("before", "after", "events", "expected", "noticed"),
    [
        (_HALF, _FULL, (_off(1, 15, 44),), "426.96", False),
        (_HALF, _FULL, (_off(16, 30, 88),), "834.50", True),
        (_HALF, _FULL, (_off(1, 15, 44), _off(16, 29, 80)), "1183.83", True),
        (_HALF, _FULL, (_off(2, 15, 40), _off(16, 30, 88)), "1222.65", True),
        (_FULL, _HALF, (_off(16, 30, 44),), "426.96", False),
        (_FULL, _HALF, (_off(1, 15, 88), _off(16, 29, 40)), "1222.65", True),
        (_FULL, _HALF, (_off(2, 15, 80), _off(16, 30, 44)), "1183.83", True),
    ],
)
def test_a_day_worked_has_the_hours_in_force_on_it(
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    expected: str,
    *,
    noticed: bool,
) -> None:
    """A day of eight hours keeps 77.63, one of four 38.81, eleven of four 426.96.

    1,261.46 less them; 44 hours alone are 44 x 9.7037 and need no limit.
    """
    assert _deducted(before, after, events) == (Decimal(expected), noticed)


@pytest.mark.parametrize(
    ("before", "after", "first", "second", "expected"),
    [
        (_HALF, _FULL, 32, 80, "1067.38"),
        (_FULL, _HALF, 64, 40, "989.76"),
    ],
)
def test_beside_a_sickness_the_count_is_the_same(
    before: WeeklyHours, after: WeeklyHours, first: int, second: int, expected: str
) -> None:
    """Sick on the 2nd and the 3rd; the 1st and the 30th are worked.

    Twelve hours worked keep 116.44.  The sickness takes 77.63 at four hours a
    day and 155.26 at eight: 1,261.46 - 116.44 - 77.63 = 1,067.39, or 989.76.
    """
    events = (_SICK, _off(6, 15, first), _off(16, 29, second))

    assert _deducted(before, after, events) == (Decimal(expected), True)
