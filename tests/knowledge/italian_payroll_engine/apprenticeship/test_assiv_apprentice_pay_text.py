"""Declared reading of 2004-2008 arts. 46/49 (CNEL deposit 3642).

The 2013 annex is missing; the sector body's 2013 summary, PDF p. 2,
corroborates the guard's steps and durations but is not a signed agreement.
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
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _base(level: str, contract: Apprentice, hired: date, competence: date) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(competence.year, competence.month),
            payment_date=competence.replace(day=27),
            employment=Employment(
                ccnl_id="vigilanza-privata-assiv",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract,
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("destination", "month", "expected"),
    [
        ("4", 1, "1350.44"),
        ("4", 12, "1350.44"),
        ("4", 13, "1450.44"),
        ("4", 24, "1450.44"),
        ("4", 25, "1528.88"),
        ("3", 1, "1450.44"),
        ("3", 12, "1450.44"),
        ("3", 13, "1528.88"),
        ("3", 24, "1528.88"),
        ("3", 25, "1723.31"),
        ("5", 1, "1350.44"),
        ("5", 12, "1350.44"),
        ("5", 13, "1450.44"),
        ("5", 24, "1450.44"),
        ("5", 25, "1450.44"),
        ("6", 1, "1350.44"),
        ("6", 12, "1350.44"),
        ("6", 13, "1350.44"),
        ("6", 24, "1350.44"),
        ("6", 25, "1350.44"),
        ("2", 17, "1723.31"),
        ("2", 18, "1946.09"),
    ],
)
def test_monthly_base_at_destination_step(
    destination: str, month: int, expected: str
) -> None:
    """The December 2026 base follows the level of the relevant completed month."""
    december = date(2026, 12, 1)
    assert _base(destination, Apprentice(month - 1), december, december) == Decimal(
        expected
    )


def test_level_one_has_no_apprenticeship() -> None:
    """Refuse the unsupported destination with its eligible levels in the message."""
    december = date(2026, 12, 1)
    with pytest.raises(
        OutOfScopeError, match="no apprenticeship track for destination level '1'"
    ):
        _base("1", Apprentice(0), december, december)


@pytest.mark.parametrize(
    ("hire_day", "december_base"), [(1, "1450.44"), (16, "1350.44"), (31, "1350.44")]
)
def test_guard_steps_after_twelve_months_of_service(
    hire_day: int, december_base: str
) -> None:
    """November pays the full level VI minimum: EUR 1,393.87 - 100 = 1,293.87.

    In December the level VI minimum is EUR 1,450.44 - 100 = 1,350.44.
    """
    hired = date(2025, 12, hire_day)
    dated = Apprentice(0, months_as_of=hired)
    november, december, january = date(2026, 11, 1), date(2026, 12, 1), date(2027, 1, 1)

    assert _base("4", dated, hired, november) == Decimal("1293.87")
    assert _base("4", dated, hired, december) == Decimal(december_base)
    assert _base("4", dated, hired, january) == Decimal("1450.44")
