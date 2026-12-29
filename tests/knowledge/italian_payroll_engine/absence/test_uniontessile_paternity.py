"""Tessile PMI Uniontessile: one more paternity day, paid by the employer.

Art. 58 of the 2025 renewal (PDF p. 7): the ten working days of the
compulsory paternity leave "è incrementato, a far data dal 1° marzo 2025 di
una giornata retribuita a carico azienda".  Operaio level 1, 1,558.00 a month,
December base 1,800.00, a day withheld at 1/26 (59.92, no clause on the leaves
of the insurers), leave from Monday 12 January 2026:

- ten days: INPS 562.61 on the ten days withheld (599.23);
- eleven days: the same INPS advance, and the eleventh day (Monday 26
  January) withheld at its quota, 59.92, and paid back by the employer;
- a multiple birth, 21 days from 2 January: INPS pays twenty days, the
  employer the twenty-first.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.events import InpsSicknessBase, PaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)


def _working_days(start: date, count: int) -> tuple[date, ...]:
    days: list[date] = []
    day = start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return tuple(days)


def _result(days: tuple[date, ...], *, multiple_birth: bool = False) -> PeriodResult:
    leave = PaternityLeaveEvent(
        days, InpsSicknessBase(Decimal(1800), Decimal(0)), multiple_birth=multiple_birth
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 31),
            employment=Employment(
                ccnl_id="tessile-pmi-uniontessile",
                level_code="1",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(30)),
            facts=PeriodFacts(events=(leave,)),
        )
    )


def _lines(
    days: tuple[date, ...], *, multiple_birth: bool = False
) -> dict[str, Decimal]:
    return {
        item.item_id.rsplit("_", 1)[1]: item.amount
        for item in _result(days, multiple_birth=multiple_birth).pay_items
        if "_evt0_" in item.item_id
    }


@pytest.mark.census("tessile-pmi-uniontessile")
@pytest.mark.parametrize(
    ("days", "multiple_birth", "expected"),
    [
        (
            _working_days(date(2026, 1, 12), 10),
            False,
            {"abs": Decimal("599.23"), "inps": Decimal("562.61")},
        ),
        (
            _working_days(date(2026, 1, 12), 11),
            False,
            {
                "abs": Decimal("599.23"),
                "inps": Decimal("562.61"),
                "ownabs": Decimal("59.92"),
                "own": Decimal("59.92"),
            },
        ),
        (
            _working_days(date(2026, 1, 2), 21),
            True,
            {
                "abs": Decimal("1198.46"),
                "inps": Decimal("1125.22"),
                "ownabs": Decimal("59.92"),
                "own": Decimal("59.92"),
            },
        ),
    ],
    ids=["ten_days", "eleventh_day", "multiple_birth"],
)
def test_the_day_after_the_statutory_ones_is_the_employer_s(
    days: tuple[date, ...], multiple_birth: bool, expected: dict[str, Decimal]
) -> None:
    """INPS keeps the statutory days; the employer pays the added one."""
    assert _lines(days, multiple_birth=multiple_birth) == expected
