"""Contoterzismo Art. 40, national professional apprenticeship schedule."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("level", "months", "gross"),
    [
        ("2", 0, "1793.53"),
        ("2", 12, "1974.03"),
        ("2", 24, "2150.35"),
        ("2", 35, "2150.35"),
        ("2", 36, "2150.35"),
        ("3", 0, "1689.28"),
        ("3", 10, "1793.53"),
        ("3", 20, "1974.03"),
        ("3", 29, "1974.03"),
        ("3", 30, "1974.03"),
        ("4", 0, "1793.53"),
        ("4", 23, "1793.53"),
        ("4", 24, "1793.53"),
        ("5", 0, "1689.28"),
    ],
)
def test_the_national_pay_schedule(level: str, months: int, gross: str) -> None:
    """Use the printed duration and count only the pay periods in its row."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="contoterzismo-caiagromec",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(
                    months, suspension_days=(), hired_on_unemployment_benefit=False
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(gross)
    destination = Decimal(
        {"2": "2150.35", "3": "1974.03", "4": "1793.53", "5": "1689.28"}[level]
    )
    assert result.period_gross >= destination * Decimal("0.70")
    noticed = any(
        item.variant == "apprentice_pay_territorial_percentage"
        and "provincial percentage schedules NOT FOUND" in item.summary
        for item in result.limitations
    )
    assert noticed == (months < {"2": 36, "3": 30, "4": 24, "5": 24}[level])
