"""Poste art. 37 cc. I and V-VIII, pp. 99-101: the holidays on a Sunday.

C. V: a 26th of the monthly pay.  C. VI, from 2025: for "la prima festività
dell'anno cadente di domenica", in its place, "un giorno di permesso
retribuito - in nessun caso monetizzabile".  C. VII: for the later ones the
worker may choose a day of leave.

The listed holidays on a Sunday are 1 November in 2026, and 25 April, 15
August and 26 December in 2027.  So November 2026 pays the month alone.  25
April 2027 is the first of its year, but L. 260/1949 art. 5 pays it: declared
reading, the day of leave is added to the pay.  4 October 2026 is a Sunday and
is not in the closed list of c. I.

Level C (annex 9, p. 177): 1,432.56 + 524.86 = 1,957.42 from September 2026,
75.29 a day; 1,522.56 + 524.86 = 2,047.42 from December 2027, 78.75 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    Weekday,
    WeeklyHours,
    WorkerCategory,
)

pytestmark = pytest.mark.census("poste-italiane-k700")

_HIRED = date(2015, 1, 1)


def _gross(
    year: int,
    month: int,
    swapped: tuple[str, ...] = (),
    rest: Weekday = Weekday.SUNDAY,
    week: int = 36,
) -> Decimal:
    return (
        PayrollEngine
        .bundled()
        .calculate_period(
            PeriodInput(
                run=PayrollRun.regular(year, month),
                payment_date=date(year, month, 27),
                employment=Employment(
                    ccnl_id="poste-italiane-k700",
                    level_code="C",
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(_HIRED, None),
                    seniority=SeniorityFact.since(
                        _HIRED, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    weekly_rest_day=rest,
                    weekly_hours=WeeklyHours(Decimal(week)),
                    full_time_weekly_hours=WeeklyHours(Decimal(36)),
                    category=WorkerCategory.IMPIEGATO,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(holidays_as_permit=swapped),
                opening_state=PeriodState.zero(),
            )
        )
        .period_gross
    )


@pytest.mark.parametrize(
    ("year", "month", "gross"),
    [
        (2026, 10, "1957.42"),
        (2026, 11, "1957.42"),
        (2027, 4, "2032.71"),
        (2027, 8, "2032.71"),
        (2027, 12, "2126.17"),
    ],
    ids=["october-2026", "november-2026", "april-2027", "august-2027", "december-2027"],
)
def test_the_holidays_on_a_sunday(year: int, month: int, gross: str) -> None:
    """Cc. V and VI: a 26th, but for the first one of the year."""
    assert _gross(year, month) == Decimal(gross)


def test_a_holiday_on_the_rest_day_of_a_shift_worker() -> None:
    """C. V: 8 December 2026 is a Tuesday, the day of rest: 75.29 more."""
    assert _gross(2026, 12, rest=Weekday.TUESDAY) == Decimal("2032.71")


def test_a_later_holiday_taken_as_leave() -> None:
    """C. VII: 15 August 2027 taken as a day of leave pays no 26th."""
    assert _gross(2027, 8, ("08-15",)) == Decimal("1957.42")


def test_a_holiday_of_the_law_is_not_swapped() -> None:
    """25 April 2027 stays paid by L. 260/1949 art. 5."""
    with pytest.raises(InvalidInputError, match="04-25"):
        _gross(2027, 4, ("04-25",))


def test_the_holiday_of_a_part_time_worker() -> None:
    """Dichiarazione a verbale, p. 102: 978.71 and a 26th of it, 37.64."""
    assert _gross(2027, 8, week=18) == Decimal("1016.35")
