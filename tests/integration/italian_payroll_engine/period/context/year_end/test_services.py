"""The change to the pay of 31 December, by the runs that read it.

Logistica level 3: (1,878.05 + 30.00) x 10 / 168 = 113.57 at the pay of 31
December 2025, 115.88 at (1,916.84 + 30.00) in 2026.  Autoscuole pays its bank
in December, at the pay of December.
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
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_HIRED = date(2025, 1, 2)


def _paid(ccnl_id: str, level: str, month: int, ended: date | None = None) -> Decimal:
    """Pay ten banked hours of 2025.

    Returns:
        The amount of the run.
    """
    left = LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(120), Decimal(0))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
            opening_state=fresh_tax_year(2026, leave_balances=(left,)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if "banca_ore" in i.item_id), Decimal(0)
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "month", "ended", "amount"),
    [
        ("logistica-trasporto-confetra", "3", 5, None, "113.57"),
        (
            "logistica-trasporto-confetra",
            "3",
            5,
            date(2026, 5, 31),
            "115.88",
        ),
        ("autoscuole-unasca", "4", 2, None, "88.81"),
    ],
    ids=["carried", "ended", "current-pay"],
)
def test_the_pay_of_the_hours(
    ccnl_id: str, level: str, month: int, ended: date | None, amount: str
) -> None:
    """Only the hours carried over go back to 31 December."""
    assert _paid(ccnl_id, level, month, ended) == Decimal(amount)


@pytest.mark.parametrize("year", [None, 2026], ids=["no-hours", "hours-of-the-year"])
def test_a_worker_hired_in_the_year_has_no_pay_of_december(year: int | None) -> None:
    """Without hours carried the run does not look for the pay before the hire."""
    hired = date(2026, 3, 2)
    left = (
        ()
        if year is None
        else (LeaveBalance(LeaveBucket.BANCA_ORE, year, Decimal(120), Decimal(0)),)
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
            opening_state=fresh_tax_year(2026, leave_balances=left),
        )
    )

    assert not any("banca_ore" in item.item_id for item in result.pay_items)
