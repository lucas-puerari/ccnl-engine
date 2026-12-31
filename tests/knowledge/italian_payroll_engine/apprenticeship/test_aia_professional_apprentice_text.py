"""Allevatori Art. 9, Area 2 stages and January 2026 regular pay."""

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


@pytest.mark.census("organizzazioni-allevatori-aia")
@pytest.mark.parametrize(
    ("level", "months", "gross"),
    [
        ("2/3", 0, "1757.61"),
        ("2/3", 12, "1791.72"),
        ("2/3", 24, "1936.72"),
        ("2/3", 35, "1936.72"),
        ("2/3", 36, "1936.72"),
        ("2/4A", 0, "1737.68"),
        ("2/4A", 8, "1757.61"),
        ("2/4A", 16, "1791.72"),
        ("2/4A", 23, "1791.72"),
        ("2/4A", 24, "1830.59"),
        ("2/4B", 0, "1659.20"),
        ("2/4B", 8, "1737.68"),
        ("2/4B", 16, "1757.61"),
        ("2/5", 0, "1659.20"),
        ("2/5", 10, "1737.68"),
        ("2/5", 19, "1737.68"),
        ("2/5", 20, "1737.68"),
    ],
)
def test_area_two_training_pay(level: str, months: int, gross: str) -> None:
    """Follow the printed stages, including level 5's missing first period."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="organizzazioni-allevatori-aia",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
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
