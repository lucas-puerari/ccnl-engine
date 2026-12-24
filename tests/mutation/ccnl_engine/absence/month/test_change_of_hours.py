"""Hours of absence in a month whose weekly hours change, by the hour.

CCNL Aziende termali, art. 35: the hours not worked are deducted at the hourly
quota.  Third level, 1,681.94 a month: 9.7037 an hour (over 173.33).  April 2026
has eleven weekdays to the 15th and eleven after it, so half of the month at 20
hours and half at 40 are paid 1,261.46, and a day has four or eight hours.
"""

from __future__ import annotations

from dataclasses import replace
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
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    ccnl: tuple[str, str] = (_CCNL, "3"),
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
            ccnl_id=ccnl[0],
            level_code=ccnl[1],
            roles=frozenset(),
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            employment_period=EmploymentPeriod(_HIRED, None),
            weekly_hours=after,
            full_time_weekly_hours=_FULL,
            month_segments=(
                MonthSegment(date(2026, 4, 1), ccnl[1], before),
                MonthSegment(date(2026, 4, 16), ccnl[1], after),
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


_STUDI = ("studi-professionali-confprofessioni", "4")
_COMMERCIO = ("commercio-confcommercio", "4")
_FIPE = ("pubblici-esercizi-fipe-angem", "4")


@pytest.mark.parametrize(
    ("ccnl", "before", "after", "events", "expected"),
    [
        (_STUDI, _FULL, _HALF, (_off(1, 15, 88),), "797.71"),
        (_STUDI, _HALF, _FULL, (_off(16, 30, 88),), "797.71"),
        (_STUDI, _FULL, _HALF, (_off(1, 15, 88), _off(16, 29, 40)), "1165.89"),
        (_STUDI, _HALF, _FULL, (_off(1, 15, 44), _off(16, 29, 80)), "1135.21"),
        (
            ("commercio-confcommercio", "4"),
            _FULL,
            _HALF,
            (_off(1, 15, 88), _off(16, 29, 40)),
            "1302.01",
        ),
        (_STUDI, _FULL, _HALF, (_off(1, 15, 88), _off(16, 27, 32)), "1098.02"),
    ],
)
def test_by_the_day_a_quota_is_of_the_hours_of_its_day(
    ccnl: tuple[str, str],
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    expected: str,
) -> None:
    """Studi 4 is paid 1,595.42 at 40 hours, 61.36 a day of 26, 30.68 at 20.

    April has 13 days of 26 on each side: 797.71 and 398.855, in all 1,196.57.
    The half at 40 hours off leaves the 398.855 of the other, whichever comes
    first; one day worked keeps 30.68 or 61.36, not the 46.02 of the mean.
    Commercio 4 is paid 1,336.27 and keeps 34.26 of 1,781.68 / 26 / 2.  The 88
    hours are over the 13 days and stop at 797.71; 32 hours more at 9.3848 are
    300.31, below the 1,104.53 the days worked leave: 1,098.02 to the cent of each.
    """
    assert _deducted(before, after, events, ccnl)[0] == Decimal(expected)


@pytest.mark.parametrize(
    ("before", "after", "events", "expected"),
    [
        (_FULL, _HALF, (_off(2, 15, 80), _off(16, 30, 44)), "1267.74"),
        (_FULL, _HALF, (_off(1, 15, 88), _off(16, 29, 40)), "1302.01"),
        (_HALF, _FULL, (_off(2, 15, 40), _off(16, 30, 88)), "1302.00"),
        (_HALF, _FULL, (_off(1, 15, 44), _off(16, 29, 80)), "1267.73"),
        (_FULL, _HALF, (_off(2, 15, 80), _off(16, 29, 40)), "1233.47"),
        (_FULL, _HALF, (_off(1, 4, 24), _off(6, 30, 108)), "1267.74"),
    ],
)
def test_the_one_quota_left_is_that_of_the_day_worked(
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    expected: str,
) -> None:
    """Commercio 4, 1,336.27: 68.53 for a day of eight hours, 34.26 for one of four.

    Only the 1st or the 30th worked, whichever side is at 40 hours; the longest
    of the 1st and the 30th; with Sunday the 5th alone out of the
    dates, the longest day the hours leave.  The hours of each stretch stop at its
    days: 12 x 68.526 and 12 x 34.263, 822.31 and 411.16, are 1,233.47 with both
    the 1st and the 30th worked.
    """
    ccnl = ("commercio-confcommercio", "4")

    assert _deducted(before, after, events, ccnl)[0] == Decimal(expected)


def test_the_hours_of_whole_days_cost_the_days() -> None:
    """The 2nd to the 29th off, twelve quotas on each side: 1,233.47 in all.

    From 40 to 20 hours, stated in hours or in days, and from 20 to 40 in hours.
    """
    ccnl = ("commercio-confcommercio", "4")
    hours = (_off(2, 15, 80), _off(16, 29, 40))
    days = tuple(replace(event, working_days=12) for event in hours)
    longer = (_off(2, 15, 40), _off(16, 29, 80))

    amounts = [
        _deducted(_FULL, _HALF, hours, ccnl)[0],
        _deducted(_FULL, _HALF, days, ccnl)[0],
        _deducted(_HALF, _FULL, longer, ccnl)[0],
    ]

    assert amounts == [Decimal("1233.47")] * 3


@pytest.mark.parametrize(
    ("ccnl", "before", "after", "hours", "expected"),
    [
        (_COMMERCIO, _FULL, _HALF, (24, 8), "274.10"),
        (_COMMERCIO, _HALF, _FULL, (12, 16), "239.84"),
        (_STUDI, _FULL, _HALF, (24, 8), "245.45"),
        (_STUDI, _HALF, _FULL, (12, 16), "214.77"),
        (_FIPE, _FULL, _HALF, (24, 8), "254.26"),
        (_FIPE, _HALF, _FULL, (12, 16), "222.48"),
    ],
)
def test_one_absence_across_the_change_costs_its_two_sides(
    ccnl: tuple[str, str],
    before: WeeklyHours,
    after: WeeklyHours,
    hours: tuple[int, int],
    expected: str,
) -> None:
    """From Monday 13 to Friday 17 April, as one absence or as two.

    Commercio 4, 68.526 at 40 hours: 3 days and 2 halves are four, 274.10; 3
    halves and 2 days are 3.5, 239.84.  Studi 4, 61.362: 245.45 and 214.77.
    FIPE 4, 63.565: 254.26 and 222.48.
    """
    first, second = hours
    sides = (_off(13, 15, first), _off(16, 17, second))

    one = _deducted(before, after, (_off(13, 17, first + second),), ccnl)[0]

    assert one == Decimal(expected)
    assert abs(one - _deducted(before, after, sides, ccnl)[0]) <= Decimal("0.01")
