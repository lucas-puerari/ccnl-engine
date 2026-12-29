"""Hours of absence of a part-timer of a CCNL that deducts each hour not worked.

CCNL Aziende termali, art. 35: the hours not worked are deducted at the hourly
quota.  Third level, 20 hours of 40 from January 2026: 840.97 in April, 9.7037
an hour (1,681.94 over 173.33).  April 2026 has 22 weekdays, 88 hours at four a
day, more than the 86.67 of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_TERME = "aziende-termali-federterme"
_HIRED = date(2026, 1, 1)
_EVERY_DAY, _THREE_DAYS, _UNEVEN = (
    (4, 4, 4, 4, 4, 0, 0),
    (8, 0, 8, 0, 4, 0, 0),
    (6, 6, 4, 2, 2, 0, 0),
)


def _run(hours: tuple[int, ...] | None, *events: WorkEvent) -> PeriodResult:
    """Return April 2026 of a worker of 20 hours.

    Returns:
        The result of the run.
    """
    week = None if hours is None else tuple(Decimal(h) for h in hours)
    return regular_period(
        ccnl_id=_TERME,
        level_code="3",
        month=4,
        employment=Employment(
            ccnl_id=_TERME,
            level_code="3",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            work_pattern=None if week is None else WorkPattern(weekday_hours=week),
        ),
        events=events,
    )


def _off(hours: int, first: int = 1) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 4, first), Decimal(hours), end_date=date(2026, 4, 30)
    )


def _noticed(result: PeriodResult) -> bool:
    return "part_time_day_hours_taken_as_even" in {i.code for i in result.issues}


@pytest.mark.census(_TERME)
@pytest.mark.parametrize(
    ("hours", "off", "expected", "noticed"),
    [
        (None, 4, "38.81", False),
        (None, 84, "802.16", True),
        (_EVERY_DAY, 84, "802.16", False),
        (_THREE_DAYS, 84, "802.16", False),
        (_UNEVEN, 84, "815.11", False),
        (_EVERY_DAY, 88, "840.97", False),
    ],
)
def test_the_hours_worked_keep_their_quota(
    hours: tuple[int, ...] | None, off: int, expected: str, *, noticed: bool
) -> None:
    """Four of 88 hours worked are paid 38.81: 840.97 less 802.16.

    84 at the hourly quota are 815.11 and would leave them 25.86.  With 6, 6,
    4, 2 and 2 hours April has 86, fewer than the 86.67 of the month: nothing
    limits the 815.11.
    """
    result = _run(hours, _off(off))

    assert result.unpaid_absence_deduction == Decimal(expected)
    assert _noticed(result) is noticed


@pytest.mark.parametrize(
    ("hours", "off", "expected", "noticed"),
    [
        (None, 52, "491.64", True),
        (_EVERY_DAY, 52, "491.64", False),
        (_UNEVEN, 52, "504.59", False),
        (None, 4, "38.81", False),
        (None, 32, "310.52", True),
    ],
)
def test_beside_a_sickness_the_hours_worked_keep_their_quota(
    hours: tuple[int, ...] | None, off: int, expected: str, *, noticed: bool
) -> None:
    """Sick from the 7th to the 9th, 3 x 38.81 = 116.44, then absent.

    At four hours a day 24 of 88 are worked: 840.97 - 24 x 9.7037 - 116.44 =
    491.64, less than 52 x 9.7037 = 504.59.  With 86 hours in the month nothing
    limits them.  32 more hours, 310.52, pass half of the pay with the
    sickness: the notice alone.
    """
    sick = SicknessEpisode("e", date(2026, 4, 7), date(2026, 4, 9))
    result = _run(hours, sick, _off(off, 13))
    (absence,) = (d for d in result.decisions if d.capability == "absence")

    assert -(absence.amount or 0) == Decimal(expected)
    assert _noticed(result) is noticed
