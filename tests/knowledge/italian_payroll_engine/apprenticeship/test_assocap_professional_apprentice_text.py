"""Consorzi Agrari Annex E, Art. 6 and the January 2026 pay table."""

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


@pytest.mark.census("consorzi-agrari-assocap")
@pytest.mark.parametrize(
    ("level", "duration", "months", "gross"),
    [
        ("4", 24, 0, "1757.44"),
        ("4", 24, 12, "1757.44"),
        ("4", 24, 24, "1902.63"),
        ("5", 24, 0, "1581.70"),
        ("5", 24, 11, "1581.70"),
        ("5", 24, 12, "1669.57"),
        ("5", 24, 23, "1669.57"),
        ("5", 24, 24, "1757.44"),
        ("3S", 36, 0, "1997.39"),
        ("3S", 36, 17, "1997.39"),
        ("3S", 36, 18, "2104.61"),
        ("3S", 36, 35, "2104.61"),
        ("3S", 36, 36, "2243.68"),
    ],
)
def test_annex_e_regular_pay(
    level: str, duration: int, months: int, gross: str
) -> None:
    """Apply the level 5 percentages and reconcile the overlapping level 4 rules."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="consorzi-agrari-assocap",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(
                    months,
                    programme_months=duration,
                    suspension_days=(),
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact(
                    months=0,
                    as_of=date(2026, 3, 1),
                    source=SenioritySource.EMPLOYER_RECORDS,
                    apprenticeship_months=duration if months >= duration else 0,
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(gross)
