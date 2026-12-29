"""Logistica, an unpaid absence of hours.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 20 c. 3 (p. 42): "permessi fino al limite di 20 ore all'anno [...] con
  facoltà di non corrispondere la retribuzione"; ten of them are paid for
  medical visits;
- art. 36 c. 6 (p. 54): two hours a day to look for work, paid "nel caso di
  licenziamento" only;
- art. 61 c. 3 (p. 86) and art. 73 c. 5 (p. 94, Sezione seconda): the hour is
  1/168 of the month.

July 2026, no increments, without the EDR of 2021 that enters no institute
(p. 83): C3 2,021.61 / 168 = 12.0334; 3rd Super 2,000.37 / 168 = 11.9070.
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_START = date(2025, 1, 1)
_STAFF, _DRIVERS = (
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
)


def _deducted(ccnl_id: str, *events: AbsenceEvent, legacy: bool = False) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 31),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl_id,
                roles=frozenset(),
                category=WorkerCategory.OPERAIO,
                level_code="3S" if ccnl_id == _STAFF else "C3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_START, None),
                seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
        )
    )
    assert result.unpaid_absence_deduction is not None
    return result.unpaid_absence_deduction


def _hours(hours: int) -> AbsenceEvent:
    return AbsenceEvent(date(2026, 7, 14), Decimal(hours))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize("legacy", [False, True])
def test_the_unpaid_hours_of_a_driver(legacy: bool) -> None:
    """2 and 4 hours at 1/168: 24.07 and 48.13."""
    assert _deducted(_DRIVERS, _hours(2), legacy=legacy) == Decimal("24.07")
    assert _deducted(_DRIVERS, _hours(4), legacy=legacy) == Decimal("48.13")


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize("legacy", [False, True])
def test_the_unpaid_hours_of_the_staff(legacy: bool) -> None:
    """2 and 4 hours at 1/168: 23.81 and 47.63."""
    assert _deducted(_STAFF, _hours(2), legacy=legacy) == Decimal("23.81")
    assert _deducted(_STAFF, _hours(4), legacy=legacy) == Decimal("47.63")


def test_a_day_keeps_the_daily_quota() -> None:
    """One working day of the staff: 2,000.37 / 22 = 90.93."""
    day = AbsenceEvent(date(2026, 7, 14), Decimal(8), working_days=1)
    assert _deducted(_STAFF, day) == Decimal("90.93")


@pytest.mark.parametrize("legacy", [False, True])
@pytest.mark.parametrize(
    ("ccnl_id", "hours", "deducted"),
    [
        (_STAFF, 120, "1428.84"),
        (_STAFF, 168, "2000.37"),
        (_DRIVERS, 120, "1444.01"),
        (_DRIVERS, 168, "2021.61"),
    ],
)
def test_many_hours_in_a_month_are_all_deducted(
    ccnl_id: str, hours: int, deducted: str, legacy: bool
) -> None:
    """120 and 168 hours of July at 1/168: not half of the month at most."""
    event = AbsenceEvent(
        date(2026, 7, 1), Decimal(hours), end_date=date(2026, 7, 31), no_pay_due=False
    )
    assert _deducted(ccnl_id, event, legacy=legacy) == Decimal(deducted)


@pytest.mark.parametrize(
    ("ccnl_id", "legacy", "deducted"),
    [
        (_STAFF, False, "1909.44"),
        (_STAFF, True, "1923.43"),
        (_DRIVERS, False, "1929.72"),
        (_DRIVERS, True, "1943.86"),
    ],
)
def test_the_hours_never_take_a_day_worked(
    ccnl_id: str, legacy: bool, deducted: str
) -> None:
    """1 to 30 July, 176 hours: the 31st is worked and keeps its quota.

    A twenty-second is 90.93 and 91.89; a twenty-sixth, Sezione seconda, 76.94
    and 77.75.  The article divides by 168 and names no end to the hours.
    """
    event = AbsenceEvent(date(2026, 7, 1), Decimal(176), end_date=date(2026, 7, 30))
    assert _deducted(ccnl_id, event, legacy=legacy) == Decimal(deducted)


def test_hours_beside_whole_days_are_deducted_too() -> None:
    """1 to 21 July, 15 days, and 30 hours after them.

    July has 23 weekdays: the 8 without a whole absence keep 8/22, 727.41, so
    the days deduct 2000.37 - 727.41 = 1272.96; 30 / 168 is 357.21.
    """
    days = AbsenceEvent(
        date(2026, 7, 1), Decimal(120), end_date=date(2026, 7, 21), working_days=15
    )
    hours = AbsenceEvent(date(2026, 7, 22), Decimal(30), end_date=date(2026, 7, 31))
    assert _deducted(_STAFF, days, hours) == Decimal("1630.17")
