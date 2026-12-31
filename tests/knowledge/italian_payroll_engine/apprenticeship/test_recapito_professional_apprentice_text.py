"""Professional apprentices under Recapito FISE Art. 10."""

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


@pytest.mark.census("recapito-corrispondenza-fise")
@pytest.mark.parametrize(
    ("level", "months", "gross"),
    [("4", 17, "1457.04"), ("4", 18, "1500.03"), ("5", 29, "1370.24")],
)
def test_art_10_regular_pay(level: str, months: int, gross: str) -> None:
    """The July 2026 base plus EDR changes halfway only for destination 4."""
    year, month = divmod(2026 * 12 + 6 - months, 12)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="recapito-corrispondenza-fise",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(months, suspension_days=()),
                employment_period=EmploymentPeriod(date(year, month + 1, 1)),
                seniority=SeniorityFact(
                    months=months,
                    as_of=date(2026, 7, 1),
                    source=SenioritySource.EMPLOYER_RECORDS,
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(gross)
