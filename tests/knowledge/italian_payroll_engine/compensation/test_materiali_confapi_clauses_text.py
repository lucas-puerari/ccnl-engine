"""Materiali da costruzione Confapi, Disciplina Lapidei (9 September 2025).

PDF pages.  Level 4 in March 2026: minimum 2,096.25 and EDR 10.33.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("materiali-costruzione-lapidei-confapi")

_CCNL = "materiali-costruzione-lapidei-confapi"
_END = date(2026, 3, 31)
_DAY = date(2026, 3, 10)


def _march(
    level: str,
    *events: WorkEvent,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    roles: frozenset[str] = frozenset(),
    hired: date = date(2025, 1, 1),
    cause: TerminationCause | None = None,
) -> PeriodResult:
    period = (
        EmploymentPeriod(hired, _END, cause, just_cause=False)
        if cause
        else EmploymentPeriod(hired, None)
    )
    return regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            category=category,
            roles=roles,
            contract_type=Permanent(),
            employment_period=period,
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=events,
    )


def _paid(result: PeriodResult, suffix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith(suffix)]


@pytest.mark.parametrize(
    ("day", "kind", "paid"),
    [
        (_DAY, OvertimeKind.WEEKDAY, "156.62"),
        (date(2026, 3, 14), OvertimeKind.SATURDAY, "168.66"),
    ],
    ids=["weekday", "sixth-day"],
)
def test_ten_hours_of_overtime(day: date, kind: OvertimeKind, paid: str) -> None:
    """Art. 19 (p. 82): 30%, and 40% on the sixth day, on 1/174.

    The base leaves the EDR out: 2,096.25 / 174 x 10 x 130% = 156.62 and
    x 140% = 168.66.
    """
    result = _march("4", OvertimeEvent(day, Decimal(10), kind=kind))

    assert _paid(result, "_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("days", "hours", "paid"),
    [(3, "72", "50.55"), (1, "24", "0.00")],
    ids=["past-24-hours", "24-hours"],
)
def test_the_mission_allowance(days: int, hours: str, paid: str) -> None:
    """Art. 36 (p. 117): 20% of the daily pay, for a mission over 24 hours.

    The daily pay is (2,096.25 + 10.33) / 25: a fifth of it, 16.85, for each
    of three days.
    """
    result = _march(
        "4",
        TravelAllowanceEvent(
            event_date=_DAY,
            days=days,
            outside_municipality=True,
            meals_lodging="none",
            mission_hours=Decimal(hours),
            travel_hours=Decimal(0),
        ),
    )

    assert _paid(result, "_evt0") == [Decimal(paid)]


def _leave_pay(event: ParentalLeaveEvent | HourlyParentalLeaveEvent) -> PeriodResult:
    return _march("4", event)


def test_ten_days_of_parental_leave() -> None:
    """Art. 52 (p. 151): the 30% of the law is made up to 50%.

    Daily base (2,096.25 + 10.33) x 13/12 / 30 = 76.07: INPS 30% for ten
    days 228.21, the employer 20% 152.14.
    """
    result = _leave_pay(
        ParentalLeaveEvent(
            date(2026, 3, 9),
            date(2026, 3, 18),
            date(2022, 1, 1),
            ParentalLeaveTaken(0, 0, 0),
            topped_up_days_before=0,
        )
    )

    assert _paid(result, "_evt0_inps") == [Decimal("228.21")]
    assert _paid(result, "_evt0_intg") == [Decimal("152.14")]


def test_parental_leave_by_the_hour() -> None:
    """Art. 52 (p. 150): the leave may be taken by the hour.

    Two half days of four hours make one day: INPS 30% of 76.07 is 22.82, the
    employer 20% 15.21.
    """
    result = _leave_pay(
        HourlyParentalLeaveEvent(
            (
                LeaveHours(date(2026, 3, 9), Decimal(4)),
                LeaveHours(date(2026, 3, 10), Decimal(4)),
            ),
            date(2022, 1, 1),
            ParentalLeaveTaken(0, 0, 0),
            Decimal(8),
            topped_up_days_before=Decimal(0),
        )
    )

    assert _paid(result, "_evt0_inps") == [Decimal("22.82")]
    assert _paid(result, "_evt0_intg") == [Decimal("15.21")]


_INTERMEDIO = frozenset({"intermedio"})
_OFFICE = WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        ("3", date(2025, 1, 1), "2397.12"),
        ("3", date(2019, 1, 1), "3645.12"),
        ("3", date(2010, 1, 1), "4904.10"),
        ("5", date(2025, 1, 1), "1096.97"),
        ("5", date(2019, 1, 1), "2223.16"),
        ("5", date(2010, 1, 1), "3363.96"),
    ],
    ids=["3-low", "3-mid", "3-high", "5-low", "5-mid", "5-high"],
)
def test_the_notice_of_an_intermedio(level: str, hired: date, indemnity: str) -> None:
    """Art. 69 b) (p. 169): by level and years, with the 13th twelfth.

    Level 3 one, one and a half and two months; levels 4 to 6 half a month,
    one, one and a half: minimum, increments of the service and EDR x 13/12.
    """
    result = _march(
        level,
        NoticeIndemnityEvent(_END),
        roles=_INTERMEDIO,
        hired=hired,
        cause=TerminationCause.DISMISSAL,
    )

    assert _paid(result, "_evt0") == [Decimal(indemnity)]


def test_the_notice_of_an_intermedio_who_resigns() -> None:
    """Art. 69 b) (p. 169): half the term, here half a month of level 3.

    (2,202.40 + 10.33) x 13/12 / 2 = 1,198.56, kept from the worker.
    """
    result = _march(
        "3",
        NoticeIndemnityEvent(_END, withheld_from_worker=True),
        roles=_INTERMEDIO,
        cause=TerminationCause.RESIGNATION,
    )

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("notice_worker")
    ] == [Decimal("1198.56")]


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        ("1", date(2025, 1, 1), "6079.21"),
        ("1", date(2019, 1, 1), "9243.23"),
        ("1", date(2010, 1, 1), "12434.89"),
        ("4", date(2025, 1, 1), "2282.13"),
        ("4", date(2019, 1, 1), "3469.99"),
        ("4", date(2010, 1, 1), "4668.26"),
        ("7", date(2025, 1, 1), "1317.15"),
        ("7", date(2019, 1, 1), "2000.32"),
        ("7", date(2010, 1, 1), "3025.08"),
    ],
    ids=[
        "1-low",
        "1-mid",
        "1-high",
        "4-low",
        "4-mid",
        "4-high",
        "7-low",
        "7-mid",
        "7-high",
    ],
)
def test_the_notice_of_an_impiegato(level: str, hired: date, indemnity: str) -> None:
    """Art. 69 c) (pp. 169-170): up to 5 years, up to 10, beyond.

    Levels 1-2 two, three, four months; 3-5 one, one and a half, two; 6-8 20
    calendar days, one, one and a half: pay x 13/12.
    """
    result = _march(
        level,
        NoticeIndemnityEvent(_END),
        category=_OFFICE,
        hired=hired,
        cause=TerminationCause.DISMISSAL,
    )

    assert _paid(result, "_evt0") == [Decimal(indemnity)]


def test_travel_hours_include_edr_and_are_capped_per_day() -> None:
    """Art. 36 (p. 116): 8 x (2,096.25 + 10.33) / 174 = 96.85.

    A 30-hour Lapidei mission adds the daily allowance of 16.85.
    """
    result = _march(
        "4",
        TravelAllowanceEvent(
            event_date=_DAY,
            days=1,
            outside_municipality=True,
            meals_lodging="none",
            mission_hours=Decimal(30),
            travel_hours=Decimal(10),
        ),
    )
    assert _paid(result, "_evt0") == [Decimal("113.70")]


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_operaio_notice_is_one_forty_hour_week(cause: TerminationCause) -> None:
    """Art. 69 a) (p. 169): 40 x (2,014.85 + 10.33) / 174 x 13/12 = 504.36."""
    resigns = cause is TerminationCause.RESIGNATION
    result = _march(
        "5",
        NoticeIndemnityEvent(_END, withheld_from_worker=resigns),
        cause=cause,
    )
    paid = (
        [i.amount for i in result.pay_items if i.item_id.startswith("notice_worker")]
        if resigns
        else _paid(result, "_evt0")
    )
    assert paid == [Decimal("504.36")]
