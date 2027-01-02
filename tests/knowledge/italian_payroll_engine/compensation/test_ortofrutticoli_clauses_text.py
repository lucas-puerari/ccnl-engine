"""Ortofrutticoli e agrumari CCNL of 19 July 2024 (FLAI text, PDF pages).

Hourly pay is the month over 173 and daily pay the month over 26 (art. 70,
p. 42).  Level 4 is paid 1,728.13 a month from June 2025 and 1,750.01 from
June 2026 (allegato 1, pp. 58-59).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    LeaveBalance,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import PeriodState

pytestmark = pytest.mark.census("ortofrutticoli-agrumari")

_CCNL = "ortofrutticoli-agrumari"
_SEASONAL = FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL)
_HIRED = date(2025, 1, 1)
_DAY = date(2026, 2, 16)


def _run(
    level: str = "4",
    month: int = 2,
    *,
    hired: date = _HIRED,
    contract: Permanent | FixedTerm | None = None,
    category: WorkerCategory | None = None,
    period: EmploymentPeriod | None = None,
    events: tuple[WorkEvent, ...] = (),
    hours: int | None = None,
    employer: EmployerProfile | None = None,
    opening_state: PeriodState | None = None,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        contract_type=contract or Permanent(),
        employment_period=period or EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
    )
    return regular_period(
        month=month,
        employment=employment,
        employer=employer or EmployerProfile(headcount=Headcount(10)),
        events=events,
        opening_state=opening_state,
        ordinary_hours_worked=None
        if hours is None
        else ContributableHours(Decimal(hours)),
    )


def _paid(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.WEEKDAY, "26.97"),
        (OvertimeKind.HOLIDAY, "28.37"),
        (OvertimeKind.NIGHT, "29.97"),
        (OvertimeKind.NIGHT_HOLIDAY, "31.97"),
    ],
    ids=["weekday", "holiday", "night", "holiday-night"],
)
def test_two_hours_of_overtime(kind: OvertimeKind, paid: str) -> None:
    """Art. 50, p. 32: 1,728.13 / 173 x 2 x 135%, 142%, 150% and 160%."""
    result = _run(events=(OvertimeEvent(_DAY, Decimal(2), kind=kind),))

    assert _paid(result, "2026-02-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "11.99"),
        (
            HolidayWorkEvent(_DAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY),
            "23.97",
        ),
    ],
    ids=["night-shift", "sunday-rest"],
)
def test_eight_hours_of_shift_night_or_of_the_weekly_rest(
    event: NightShiftEvent | HolidayWorkEvent, paid: str
) -> None:
    """The premium alone on eight hours: 15% by art. 48, 30% by art. 54.

    1,728.13 / 173 x 8 = 79.91; art. 48 (p. 31) adds 11.99 in a regular night
    shift, art. 54 (p. 35) 23.97 on the Sunday with a compensatory rest.
    """
    result = _run(events=(event,))

    assert _paid(result, "2026-02-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("contract", "quotas"),
    [(Permanent(), ["134.62"]), (_SEASONAL, [])],
    ids=["permanent", "seasonal"],
)
def test_the_holidays_of_a_sunday(
    contract: Permanent | FixedTerm, quotas: list[str]
) -> None:
    """Art. 55, p. 35: a listed holiday on a Sunday pays one more daily quota.

    November 2026 has two, Ognissanti on Sunday 1 and 4 November (art. 61):
    2 x 1,750.01 / 26 = 134.62.  The seasonal worker takes them in the
    percentage of art. 72.
    """
    result = _run(
        month=11,
        contract=contract,
        category=WorkerCategory.OPERAIO,
        hours=120 if contract is _SEASONAL else None,
    )

    assert _paid(result, "sunday_holiday") == [Decimal(q) for q in quotas]


def test_the_permits_not_taken_are_paid_in_december() -> None:
    """Art. 56, p. 36: 66 hours a year, paid at the pay then in force.

    726 twelfths by November and 66 in December: 66 h x 1,750.01 / 173 =
    667.63.
    """
    november = LeaveBalance(LeaveBucket.ROL, 2026, Decimal(66 * 11), Decimal(0))
    result = _run(
        month=12,
        employer=EmployerProfile(headcount=Headcount(10), permit_carryover=False),
        opening_state=fresh_tax_year(2026, leave_balances=(november,)),
    )

    assert _paid(result, "leave_rol") == [Decimal("667.63")]


def test_the_seasonal_indemnity_leaves_overtime_out() -> None:
    """Art. 72, p. 42: the hours at 1/173 and 34.45% of them, overtime apart.

    July 2026: 1,750.01 / 173 x 120 = 1,213.88, and 34.45% of it 418.18; two
    hours of weekday overtime add 27.31 and nothing to the indemnity.
    """
    result = _run(
        month=7,
        contract=_SEASONAL,
        category=WorkerCategory.OPERAIO,
        hours=120,
        events=(OvertimeEvent(date(2026, 7, 6), Decimal(2)),),
    )

    assert _paid(result, "base_salary") == [Decimal("1213.88")]
    assert _paid(result, "indennita_stagionale") == [Decimal("418.18")]
    assert _paid(result, "2026-07-regular_evt0") == [Decimal("27.31")]


@pytest.mark.parametrize(
    ("ended", "employer_share"),
    [
        (None, ["10.00"]),
        (date(2026, 12, 31), ["10.00"]),
        (date(2026, 4, 30), []),
    ],
    ids=["permanent", "twelve-months", "four-months"],
)
def test_the_contribution_to_fondo_est(
    ended: date | None, employer_share: list[str]
) -> None:
    """Art. 23, p. 16: 10 euro a month, fixed terms of five months or more."""
    result = _run(
        contract=FixedTerm() if ended else Permanent(),
        period=EmploymentPeriod(
            date(2026, 1, 1),
            ended,
            TerminationCause.FIXED_TERM_EXPIRY if ended else None,
        ),
    )

    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("fondo_est") and i.item_id.endswith("_er")
    ] == [Decimal(a) for a in employer_share]


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        ("Q", date(2025, 1, 1), "5953.52"),
        ("2", date(2021, 12, 1), "2389.33"),
        ("2", date(2021, 11, 1), "3584.00"),
        ("3", date(2018, 1, 1), "3476.95"),
        ("4", date(2012, 1, 1), "3246.27"),
        ("6", date(2025, 1, 1), "933.06"),
        ("7", date(2010, 1, 1), "1294.43"),
    ],
    ids=["Q", "2-five-years", "2-past-five", "3", "4-past-ten", "6", "7-past-ten"],
)
def test_the_notice_not_given_on_dismissal(
    level: str, hired: date, indemnity: str
) -> None:
    """Art. 94, pp. 49-50: calendar days, with the 13th and 14th.

    Pay in November 2026 plus the triennial increments of art. 81 (p. 45),
    x 14/12 x days/30: Q 2,551.51 (function allowance included) for 60 days;
    level 2 2,048.00 for 30 days at five years completed and 45 a month
    later; 3 1,986.83 for 45; 4 1,855.01 for 45; 6 1,599.53 for 15; 7
    1,664.27 for 20.
    """
    end = date(2026, 11, 30)
    result = _run(
        level,
        11,
        hired=hired,
        period=EmploymentPeriod(
            hired, end, TerminationCause.DISMISSAL, just_cause=False
        ),
        events=(NoticeIndemnityEvent(end),),
    )

    assert _paid(result, "2026-11-regular_evt0") == [Decimal(indemnity)]


def test_the_notice_withheld_on_resignation() -> None:
    """Artt. 92 and 94, p. 49: the employer may keep the same amount.

    Level 6, 15 days: 1,599.53 x 14/12 x 15/30 = 933.06.
    """
    end = date(2026, 11, 30)
    result = _run(
        "6",
        11,
        period=EmploymentPeriod(
            _HIRED, end, TerminationCause.RESIGNATION, just_cause=False
        ),
        events=(NoticeIndemnityEvent(end, withheld_from_worker=True),),
    )

    assert _paid(result, "notice_worker_debt") == [Decimal("933.06")]
