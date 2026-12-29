"""Acconciatura: the ferie, the permits and what is paid of those left.

CCNL of 3 October 2011, PDF pages.

- Art. 33 (pp. 39-40): 20 days of ferie on five days a week, 24 on six; 22 and 26
  past five years of service; "un dodicesimo [...] per ogni mese di servizio".
- Art. 14 (p. 22): 16 hours of permits a year, a month of 15 days or more counting
  whole, those not taken paid "entro il 31 gennaio dell'anno successivo".
- Art. 28 point 4 (p. 37): "4 giorni di riposo compensativo retribuito (8 ore per
  regime di prestazione su 5 giorni e 6,34 ore per prestazione su 6 giorni)", those
  not taken paid in the first pay after the year.

Level 3 in March 2026, hired in January 2020: 1,472.00 + 23.25 = 1,495.25, / 173 =
8.643064 an hour; a day of ferie is 8 hours, 69.1445, or a sixth of 40, 57.6204.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_HIRED = date(2020, 1, 1)
_YOUNG = EmploymentPeriod(date(2023, 1, 1))
_ROL, _EX = LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA


def _march(**worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        ccnl_id=_ID, level_code="3", category=WorkerCategory.OPERAIO, **worker
    )


def _year(result: PeriodResult) -> dict[str, str]:
    return {
        str(b.bucket): str(round(b.accrued * 12, 2).normalize())
        for b in result.leave_balances
        if b.accrued
    }


@pytest.mark.parametrize(
    ("worker", "ferie", "abolished"),
    [
        ({"employment_period": _YOUNG}, "2E+1", "32"),
        ({}, "22", "32"),
        ({"employment_period": _YOUNG, "full_time_week_days": 6}, "24", "25.36"),
        ({"full_time_week_days": 6}, "26", "25.36"),
    ],
    ids=["five-days", "five-days-past-five-years", "six-days", "six-days-past-five"],
)
def test_the_leave_of_a_year(
    worker: dict[str, Any], ferie: str, abolished: str
) -> None:
    """A twelfth of each in the month."""
    assert _year(_march(**worker)) == {
        "ferie": ferie,
        "rol": "16",
        "ex_festivita": abolished,
    }


@pytest.mark.parametrize(
    ("day", "accrued"), [(17, {"ferie", "rol", "ex_festivita"}), (18, set())]
)
def test_the_first_month(day: int, accrued: set[str]) -> None:
    """Hired on 17 and 18 March: 15 and 14 days of the month."""
    result = _march(employment_period=EmploymentPeriod(date(2026, 3, day)))

    assert set(_year(result)) == accrued


def test_the_permits_of_a_part_time() -> None:
    """Art. 20 (p. 26): the hours by the ratio, the days of ferie whole."""
    half = WeeklyHours(Decimal(20))
    result = _march(weekly_hours=half, full_time_weekly_hours=WeeklyHours(Decimal(40)))

    assert _year(result) == {"ferie": "22", "rol": "8", "ex_festivita": "16"}


def _january(*left: LeaveBalance, month: int = 1) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=fresh_tax_year(2026, leave_balances=left),
        )
    )


def _balance(bucket: LeaveBucket, hours: int) -> LeaveBalance:
    return LeaveBalance(bucket, 2025, Decimal(hours) * 12, Decimal(0))


def test_the_hours_left_are_paid_in_january() -> None:
    """16 and 8 hours of 2025 at the hourly pay of January 2026."""
    result = _january(_balance(_ROL, 16), _balance(_EX, 8))

    assert sorted(amounts(result, "leave_")) == [Decimal("69.14"), Decimal("138.29")]


@pytest.mark.parametrize(
    ("week_days", "paid"),
    [(5, ("126.76", "11.52", "23.05")), (6, ("124.84", "11.52", "18.27"))],
    ids=["five-days", "six-days"],
)
def test_the_leave_left_at_the_end(week_days: int, paid: tuple[str, ...]) -> None:
    """The twelfth of March of the days and of the hours.

    22 / 12 x 69.1445 = 126.76; 26 / 12 x 57.6204 = 124.84; 16 / 12, 32 / 12 and
    25.36 / 12 hours x 8.643064.
    """
    period = EmploymentPeriod(_HIRED, date(2026, 3, 31), TerminationCause.RESIGNATION)
    result = _march(employment_period=period, full_time_week_days=week_days)

    assert [
        amounts(result, f"leave_{bucket}")[0] for bucket in ("ferie", _ROL, _EX)
    ] == [Decimal(p) for p in paid]
