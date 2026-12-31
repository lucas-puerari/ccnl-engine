"""Vetro Art. 58 and the January 2026 minima in renewal PDF pp. 3-4."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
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


@pytest.mark.census("vetro-meccanizzato-assovetro")
@pytest.mark.parametrize(
    ("level", "subsector", "duration", "elapsed", "below", "gross"),
    [
        ("D3", None, 36, 0, 2, "2091.25"),
        ("D3", None, 36, 17, 2, "2091.25"),
        ("D3", None, 36, 18, 2, "2245.46"),
        ("D3", None, 36, 35, 2, "2259.40"),
        ("D3", None, 36, 36, 2, "2318.56"),
        ("TR_4", "trasformazione", 18, 0, 2, "1317.51"),
        ("TR_4", "trasformazione", 18, 9, 2, "1467.77"),
        ("TR_4", "trasformazione", 18, 17, 2, "1467.77"),
        ("TR_4", "trasformazione", 18, 18, 2, "1572.39"),
        ("SO_4", "soffio", 18, 0, 1, "1362.43"),
        ("SO_4", "soffio", 18, 9, 1, "1362.43"),
        ("SO_4", "soffio", 18, 17, 1, "1362.43"),
        ("SO_4", "soffio", 18, 18, 1, "1458.42"),
        ("LD_F", "lampade_display", 12, 0, 2, "1330.19"),
        ("LD_F", "lampade_display", 12, 6, 2, "1412.46"),
        ("LD_F", "lampade_display", 12, 11, 2, "1412.46"),
        ("LD_F", "lampade_display", 12, 12, 2, "1552.52"),
        ("TR_2", "trasformazione", 18, 0, 1, "1181.59"),
        ("LD_L", "lampade_display", 12, 0, 0, "1125.88"),
    ],
)
def test_pay_by_half_and_after_qualification(
    level: str,
    subsector: str | None,
    duration: int,
    elapsed: int,
    below: int,
    gross: str,
) -> None:
    """The two halves use the stated term and the pay table of the sector."""
    hire_year, hire_month = divmod(2026 * 12 + 2 - elapsed, 12)
    hire = date(hire_year, hire_month + 1, 1)
    end_year, end_month = divmod(hire_year * 12 + hire_month + duration, 12)
    qualification = date(end_year, end_month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="vetro-meccanizzato-assovetro",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(
                    elapsed,
                    programme_months=duration,
                    training_ends_on=qualification - timedelta(days=1),
                    levels_below=below,
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(hire),
                seniority=SeniorityFact.since(hire, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=replace(EMPLOYER, subsector=subsector),
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(gross)
