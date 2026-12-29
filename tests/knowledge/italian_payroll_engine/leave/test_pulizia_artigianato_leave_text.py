"""Pulizia artigianato: the ferie, the permits and the bank of hours.

CCNL of 18 September 2014, PDF pages.

- Art. 21 (p. 12): 16 hours of permits a year, the ones left "direttamente
  retribuiti", and "una ulteriore indennità pari a 8 ore" in a flexible year.
- Art. 23 (p. 13): 32 hours for the abolished holidays, those left paid at 30
  September of the next year; a month counts from 15 days.
- Art. 24 (p. 13): 22 days of ferie, 26 in a week of six; a month counts when
  over 15 days.
- Art. 28 (pp. 17-18): the overtime banked with its premium in hours and 5% more,
  the hours left "sulla base della paga oraria in atto a quella data".

By hand, level 5 from July 2026, hired in January 2020: 1,329.97 + 51.12 + 88.17
= 1,469.26, / 173 = 8.492832 an hour; in March 1,444.26, / 22 = 65.6482 a day.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_CCNL = "pulizia-artigianato-confartigianato"
_HIRED = date(2020, 1, 1)
_BANK, _ROL, _EX = LeaveBucket.BANCA_ORE, LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA


def _march(*events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(*events, ccnl_id=_CCNL, level_code="5", **worker)


def _run(month: int, *events: WorkEvent, left: tuple[LeaveBalance, ...]) -> Any:  # noqa: ANN401
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026, leave_balances=left),
        )
    )


def _balance(bucket: LeaveBucket, hours: str, year: int = 2026) -> LeaveBalance:
    return LeaveBalance(bucket, year, Decimal(hours) * 12, Decimal(0))


def _year(result: PeriodResult) -> dict[str, int]:
    return {
        str(b.bucket): round(b.accrued * 12) for b in result.leave_balances if b.accrued
    }


@pytest.mark.parametrize(
    ("worker", "year"),
    [
        ({}, {"ferie": 22, "ex_festivita": 32, "rol": 16}),
        ({"full_time_week_days": 6}, {"ferie": 26, "ex_festivita": 32, "rol": 16}),
        (
            {"roles": frozenset({"flessibilita_oltre_40"})},
            {"ferie": 22, "ex_festivita": 32, "rol": 24},
        ),
    ],
    ids=["five-days", "six-days", "flexible-year"],
)
def test_the_leave_of_a_year(worker: dict[str, Any], year: dict[str, int]) -> None:
    """A twelfth of each in the month; 16 and 8 hours in a flexible year."""
    assert _year(_march(**worker)) == year


@pytest.mark.parametrize(
    ("day", "ferie", "permits"), [(16, 22, 32), (17, 22, 32), (18, 0, 0)]
)
def test_the_first_month(day: int, ferie: int, permits: int) -> None:
    """Hired on 16, 17 and 18 March: 16, 15 and 14 days of the month.

    Sixteen days earn both.  Fifteen earn the permits, "pari o superiore a 15
    giorni", and not the ferie, "superiore a 15 giorni".
    """
    ferie = 0 if day == 17 else ferie
    year = _year(_march(employment_period=EmploymentPeriod(date(2026, 3, day))))

    assert (year.get("ferie", 0), year.get("ex_festivita", 0)) == (ferie, permits)


def test_the_permits_of_the_year_are_paid_in_december() -> None:
    """Fourteen hours and two thirds, and the twelfth of December: 16 x 8.492832."""
    left = LeaveBalance(_ROL, 2026, Decimal(176), Decimal(0))

    assert amounts(_run(11, left=(left,)), "leave_") == []
    assert amounts(_run(12, left=(left, _balance(_EX, "20"))), "leave_") == [
        Decimal("135.89")
    ]


def test_the_permits_taken_are_not_paid() -> None:
    """Four of the sixteen hours taken in December: 12 x 8.492832."""
    left = LeaveBalance(_ROL, 2026, Decimal(176), Decimal(0))
    taken = LeaveTakenEvent(date(2026, 12, 9), _ROL, Decimal(4))

    assert amounts(_run(12, taken, left=(left,)), "leave_") == [Decimal("101.91")]


def test_the_abolished_holidays_are_paid_in_september() -> None:
    """Eight hours of 2025 left at 30 September 2026, and not before."""
    left = (_balance(_ROL, "8"), _balance(_EX, "8", 2025))

    assert amounts(_run(8, left=left), "leave_") == []
    assert amounts(_run(9, left=left), "leave_") == [Decimal("67.94")]


@pytest.mark.parametrize(
    ("kind", "hours"),
    [
        pytest.param(OvertimeKind.WEEKDAY, "10.5", id="weekday"),
        pytest.param(OvertimeKind.NIGHT, "12.6", id="night"),
        pytest.param(OvertimeKind.HOLIDAY, "13.86", id="holiday"),
        pytest.param(OvertimeKind.NIGHT_HOLIDAY, "14.7", id="holiday-night"),
    ],
)
def test_eight_hours_in_the_bank(kind: OvertimeKind, hours: str) -> None:
    """8 x 1.25, 1.50, 1.65 and 1.75, then 5% more; nothing is paid at once."""
    result = _run(
        3, OvertimeEvent(date(2026, 3, 10), Decimal(8), kind=kind, banked=True), left=()
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is _BANK)

    assert bank.accrued == Decimal(hours)
    assert result.period_gross == Decimal("1444.26")


def test_the_bank_left_is_paid_in_december() -> None:
    """10.5 x 8.492832, the hourly pay of December."""
    left = (_balance(_BANK, "10.5"),)

    assert amounts(_run(12, left=left), "leave_banca_ore") == [Decimal("89.17")]


def test_the_leave_left_at_the_end() -> None:
    """The twelfth of March: 22/12 days, 32/12 hours and 16/12 hours.

    1.8333 x 65.6482 = 120.36; 2.6667 x 8.348324 = 22.26; 1.3333 x 8.348324 =
    11.13.
    """
    period = EmploymentPeriod(_HIRED, date(2026, 3, 31), TerminationCause.RESIGNATION)
    result = _march(employment_period=period)

    assert [
        amounts(result, f"leave_{bucket}")[0] for bucket in ("ferie", _EX, _ROL)
    ] == [Decimal("120.36"), Decimal("22.26"), Decimal("11.13")]
