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
from italian_payroll_engine.employment.apprentice.rules import on_month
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


def _base(level: str, month: int) -> Decimal:
    hired = date(2026, 12, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 31),
            employment=Employment(
                ccnl_id="vigilanza-privata-assiv",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(month - 1, months_as_of=hired),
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
    assert _base(destination, month) == Decimal(expected)


def test_level_one_has_no_apprenticeship() -> None:
    """Refuse the unsupported destination with its eligible levels in the message."""
    with pytest.raises(
        OutOfScopeError, match="no apprenticeship track for destination level '1'"
    ):
        _base("1", 1)


def test_calendar_month_from_a_first_day_hire() -> None:
    """The period engine advances from months_as_of to the competence month."""
    hired = date(2025, 12, 1)
    assert on_month(Apprentice(0, months_as_of=hired), 2026, 11).months_elapsed == 11
    assert on_month(Apprentice(0, months_as_of=hired), 2026, 12).months_elapsed == 12
    # Known limitation: the engine ignores the day of a mid-month hire.
    assert (
        on_month(
            Apprentice(0, months_as_of=date(2025, 12, 20)), 2026, 12
        ).months_elapsed
        == 12
    )
