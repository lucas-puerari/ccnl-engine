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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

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
    opening: str | None = None,
) -> tuple[Decimal, bool]:
    """Return what the absences of April deduct, and whether a notice comes.

    The level is that of ``ccnl``, or ``opening`` up to the 15th.

    Returns:
        The sum of the absences alone, without a sickness.
    """
    result = _result(before, after, events, ccnl, opening)
    absences = [
        d.amount or Decimal(0) for d in result.decisions if d.capability == "absence"
    ]
    return -sum(absences, Decimal(0)), _NOTICE in {i.code for i in result.issues}


def _result(
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    ccnl: tuple[str, str],
    opening: str | None = None,
) -> PeriodResult:
    """Return the run of April, the terms changing on the 16th.

    Returns:
        The result.
    """
    return calculate_period(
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
                MonthSegment(date(2026, 4, 1), opening or ccnl[1], before),
                MonthSegment(date(2026, 4, 16), ccnl[1], after),
            ),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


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
_TURISMO = ("turismo-federalberghi", "4")
_LOGISTICA = ("logistica-trasporto-confetra", "3")


@pytest.mark.parametrize(
    ("ccnl", "before", "after", "events", "expected"),
    [
        (_STUDI, _FULL, _HALF, (_off(1, 15, 88),), "797.71"),
        (_STUDI, _HALF, _FULL, (_off(16, 30, 88),), "797.71"),
        (_STUDI, _FULL, _HALF, (_off(1, 15, 88), _off(16, 29, 40)), "1165.88"),
        (_STUDI, _HALF, _FULL, (_off(1, 15, 44), _off(16, 29, 80)), "1135.21"),
        (
            ("commercio-confcommercio", "4"),
            _FULL,
            _HALF,
            (_off(1, 15, 88), _off(16, 29, 40)),
            "1302.00",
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
        (_FULL, _HALF, (_off(2, 15, 80), _off(16, 30, 44)), "1267.73"),
        (_FULL, _HALF, (_off(1, 15, 88), _off(16, 29, 40)), "1302.00"),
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

    From 40 to 20 hours and from 20 to 40, stated in hours or in days.
    """
    shorter = (_off(2, 15, 80), _off(16, 29, 40))
    longer = (_off(2, 15, 40), _off(16, 29, 80))

    amounts = [
        _deducted(before, after, events, _COMMERCIO)[0]
        for before, after, hours in ((_FULL, _HALF, shorter), (_HALF, _FULL, longer))
        for events in (hours, tuple(_in_days(event, 12) for event in hours))
    ]

    assert amounts == [Decimal("1233.47")] * 4


def _in_days(event: AbsenceEvent, days: int) -> AbsenceEvent:
    return replace(event, working_days=days)


@pytest.mark.parametrize(
    ("ccnl", "before", "after", "hours", "expected"),
    [
        (_COMMERCIO, _FULL, _HALF, (24, 8), "274.10"),
        (_COMMERCIO, _HALF, _FULL, (12, 16), "239.84"),
        (_STUDI, _FULL, _HALF, (24, 8), "245.45"),
        (_STUDI, _HALF, _FULL, (12, 16), "214.77"),
        (_FIPE, _FULL, _HALF, (24, 8), "254.26"),
        (_FIPE, _HALF, _FULL, (12, 16), "222.48"),
        (_TURISMO, _FULL, _HALF, (24, 8), "255.49"),
        (_TURISMO, _HALF, _FULL, (12, 16), "223.56"),
    ],
)
def test_one_absence_across_the_change_costs_its_two_sides(
    ccnl: tuple[str, str],
    before: WeeklyHours,
    after: WeeklyHours,
    hours: tuple[int, int],
    expected: str,
) -> None:
    """From Monday 13 to Friday 17 April, in hours or in days, as one or as two.

    Commercio 4, 68.526 at 40 hours: 3 days and 2 halves are four, 274.10; 3
    halves and 2 days are 3.5, 239.84.  Studi 4, 61.362: 245.45 and 214.77.
    FIPE 4, 63.565: 254.26 and 222.48.  Turismo 4, 63.873: 255.49 and 223.56.
    """
    first, second = hours
    one = _off(13, 17, first + second)
    two = (_off(13, 15, first), _off(16, 17, second))
    in_days = (_in_days(two[0], 3), _in_days(two[1], 2))

    assert _deducted(before, after, (one,), ccnl)[0] == Decimal(expected)
    assert _deducted(before, after, (_in_days(one, 5),), ccnl)[0] == Decimal(expected)
    for sides in (two, in_days):
        amount = _deducted(before, after, sides, ccnl)[0]
        assert abs(amount - Decimal(expected)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("first", "last", "days", "up", "down"),
    [
        (15, 15, 1, "34.26", "68.53"),
        (15, 16, 2, "102.79", "102.79"),
        (16, 17, 2, "137.05", "68.53"),
        (13, 15, 3, "102.79", "205.58"),
    ],
    ids=["eve", "from-the-eve", "from-the-change", "up-to-the-eve"],
)
def test_the_days_around_the_change(
    first: int, last: int, days: int, up: str, down: str
) -> None:
    """Commercio 4, 68.526 a day at 40 hours and 34.263 at 20, from the 16th."""
    event = _in_days(_off(first, last, 8 * days), days)

    assert _deducted(_HALF, _FULL, (event,), _COMMERCIO)[0] == Decimal(up)
    assert _deducted(_FULL, _HALF, (event,), _COMMERCIO)[0] == Decimal(down)


@pytest.mark.parametrize(
    ("ccnl", "days", "expected"),
    [
        (_COMMERCIO, 10, "1027.89"),
        (_STUDI, 10, "920.43"),
        (_FIPE, 10, "953.48"),
        (_TURISMO, 10, "958.10"),
        (_LOGISTICA, 10, "1327.39"),
    ],
)
def test_the_limit_counts_each_absence_at_its_days(
    ccnl: tuple[str, str], days: int, expected: str
) -> None:
    """From 20 to 40 hours, ten days on each side: ten halves and ten days.

    Fifteen quotas: 15 x 68.526, 61.362, 63.565, 63.873 and 88.493.  All at 40
    hours they were twenty, over the limit of the month.
    """
    sides = (_in_days(_off(2, 15, 40), days), _in_days(_off(16, 29, 80), days))

    amount = _deducted(_HALF, _FULL, sides, ccnl)[0]

    assert amount == Decimal(expected)


def test_ten_days_before_the_change_are_ten_halves() -> None:
    """Studi 4, from 20 to 40 hours: 10 x 30.681 = 306.81, not nine whole days."""
    event = _in_days(_off(1, 14, 40), 10)

    assert _deducted(_HALF, _FULL, (event,), _STUDI)[0] == Decimal("306.81")


@pytest.mark.parametrize(
    ("ccnl", "days", "up", "down"),
    [
        (_COMMERCIO, 5, "308.37", "205.58"),
        (_LOGISTICA, 4, "309.73", "221.23"),
    ],
)
def test_a_sunday_of_the_absence_weighs_on_no_side(
    ccnl: tuple[str, str], days: int, up: str, down: str
) -> None:
    """Wednesday 15 to Monday 20 April: one day before the change, the rest after.

    Commercio 4 counts four after it, the Saturday too: 34.263 + 4 x 68.526, or
    68.526 + 4 x 34.263.  Logistica 3 three: 44.246 + 3 x 88.493, or 88.493 + 3 x
    44.246.
    """
    event = _in_days(_off(15, 20, 8 * days), days)

    assert _deducted(_HALF, _FULL, (event,), ccnl)[0] == Decimal(up)
    assert _deducted(_FULL, _HALF, (event,), ccnl)[0] == Decimal(down)


def test_a_day_the_divisor_does_not_count_has_its_own_hours() -> None:
    """Commercio 4, Sunday 19 April alone, stated as a day: 34.26 at 20 hours."""
    event = _in_days(_off(19, 19, 4), 1)

    assert _deducted(_FULL, _HALF, (event,), _COMMERCIO)[0] == Decimal("34.26")


def test_a_change_of_level_alone_keeps_the_quotas_before_it() -> None:
    """Logistica from Q to 6J on the 16th: ten of eleven days at Q, all deducted."""
    ccnl = ("logistica-trasporto-confetra", "6J")
    day = _in_days(_off(1, 1, 8), 1)
    ten = _in_days(_off(1, 14, 80), 10)

    one = _deducted(_FULL, _FULL, (day,), ccnl, "Q")[0]

    assert one == Decimal("119.39")
    assert _deducted(_FULL, _FULL, (ten,), ccnl, "Q")[0] == Decimal("1193.92")


@pytest.mark.parametrize(("before", "after"), [(_HALF, _FULL), (_FULL, _HALF)])
def test_the_notice_of_the_saturday_tells_what_is_deducted(
    before: WeeklyHours, after: WeeklyHours
) -> None:
    """Commercio 4, five days on each side of the change: 5 x 102.79 = 513.95.

    With the two Saturdays 6 x 102.79 = 616.74, whichever side is at 40 hours.
    """
    weeks = (_in_days(_off(6, 10, 40), 5), _in_days(_off(20, 24, 40), 5))

    result = _result(before, after, weeks, _COMMERCIO)

    (message,) = (i.message for i in result.issues if "Saturdays" in i.message)
    assert "hold 10 working days: they deduct 513.95, 12 days" in message
    assert "would deduct 616.74, 102.79 more" in message
    assert _deducted(before, after, weeks, _COMMERCIO)[0] == Decimal("513.95")


@pytest.mark.parametrize(
    ("before", "after", "days", "expected"),
    [
        (_HALF, _FULL, (1, 14), "381.12"),
        (_HALF, _FULL, (16, 29), "685.26"),
        (_FULL, _HALF, (1, 14), "762.25"),
        (_FULL, _HALF, (16, 29), "342.63"),
    ],
)
def test_the_level_and_the_hours_change_together(
    before: WeeklyHours, after: WeeklyHours, days: tuple[int, int], expected: str
) -> None:
    """Commercio from 3 to 4: ten days of 76.225 or 68.526, or ten halves."""
    event = _in_days(_off(*days, 80), 10)

    assert _deducted(before, after, (event,), _COMMERCIO, "3")[0] == Decimal(expected)


def test_the_notice_of_a_part_timer_is_of_his_own_days() -> None:
    """Commercio 4 at 20 hours, a week in hours or days: 5 or 6 x 34.263."""
    result = _result(_HALF, _HALF, (_off(6, 10, 20),), _COMMERCIO)
    in_days = _result(_HALF, _HALF, (_in_days(_off(6, 10, 20), 5),), _COMMERCIO)

    for run in (result, in_days):
        (message,) = (i.message for i in run.issues if "Saturdays" in i.message)
        assert "hold 5 working days: they deduct 171.32, 6 days" in message
        assert "would deduct 205.58, 34.26 more" in message


@pytest.mark.parametrize(
    ("before", "after", "levels", "days", "expected"),
    [
        (_FULL, _HALF, ("Q", "6J"), (1, 14), "1193.92"),
        (_HALF, _FULL, ("6J", "Q"), (16, 29), "1193.92"),
        (_HALF, _FULL, ("6J", "Q"), (1, 14), "374.72"),
        (_FULL, _HALF, ("Q", "6J"), (16, 29), "374.72"),
    ],
)
def test_the_days_worked_keep_the_pay_of_their_level(
    before: WeeklyHours,
    after: WeeklyHours,
    levels: tuple[str, str],
    days: tuple[int, int],
    expected: str,
) -> None:
    """Logistica, Q at 119.392 a day and 6J at 37.473: ten of one or the other.

    The eleven days left on the other side and the one beside them keep 531.59
    or 1,350.78 of the 1,725.51 of the month: the limit takes nothing away.  At
    the mean of the two levels they would keep a hundred more.
    """
    event = _in_days(_off(*days, 80), 10)
    ccnl = ("logistica-trasporto-confetra", levels[1])

    amount = _deducted(before, after, (event,), ccnl, levels[0])[0]

    assert amount == Decimal(expected)


@pytest.mark.parametrize("days", [None, 5], ids=["hours", "days"])
@pytest.mark.parametrize(
    ("before", "after", "hours", "expected"),
    [(_HALF, _FULL, 28, "251.60"), (_FULL, _HALF, 32, "300.47")],
    ids=["20-to-40", "40-to-20"],
)
def test_by_the_hour_each_date_has_its_own_hours_and_level(
    before: WeeklyHours, after: WeeklyHours, hours: int, expected: str, days: int | None
) -> None:
    """From level 3 to 5 on the 16th, away from the 13th to the 17th.

    A day of level 3 is 38.81 at four hours and 77.63 at eight, one of level 5
    67.58 at eight and 33.79 at four: three and two are 251.59 and 300.47.  An
    even spread of the hours would take 257.63 and 294.43.
    """
    event = replace(_off(13, 17, hours), working_days=days)

    found, _ = _deducted(before, after, (event,), (_CCNL, "5"), opening="3")

    assert found == Decimal(expected)


@pytest.mark.parametrize(
    ("before", "after", "events", "expected"),
    [
        (_HALF, _FULL, (_off(1, 15, 44), _off(16, 28, 72)), "1017.40"),
        (_HALF, _FULL, (_off(2, 15, 40), _off(16, 30, 88)), "1113.74"),
        (_FULL, _HALF, (_off(1, 15, 88), _off(16, 28, 36)), "1139.42"),
        (_FULL, _HALF, (_off(2, 15, 80), _off(16, 30, 44)), "1129.37"),
    ],
)
def test_the_hours_worked_keep_the_pay_of_their_level(
    before: WeeklyHours,
    after: WeeklyHours,
    events: tuple[WorkEvent, ...],
    expected: str,
) -> None:
    """From level 3 to 5 on the 16th; the last two days or the first are worked.

    1,152.55 up and 1,207.00 down, less two days of level 5 (67.58 or 33.79
    each) or one of level 3 (38.81 or 77.63).
    """
    found, _ = _deducted(before, after, events, (_CCNL, "5"), opening="3")

    assert found == Decimal(expected)
