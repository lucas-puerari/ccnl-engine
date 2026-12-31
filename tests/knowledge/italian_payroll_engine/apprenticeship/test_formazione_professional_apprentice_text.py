"""Formazione professionale Annex 12, contractual minima by training year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("formazione-professionale")
@pytest.mark.parametrize(
    ("level", "months", "gross"),
    [
        ("I", 0, "1145.19"),
        ("I", 11, "1145.19"),
        ("I", 12, "1226.99"),
        ("I", 23, "1226.99"),
        ("I", 24, "1308.79"),
        ("I", 35, "1308.79"),
        ("I", 36, "1635.99"),
        ("VI", 0, "1632.00"),
        ("VI", 12, "1748.57"),
        ("VI", 24, "1865.14"),
        ("VI", 36, "2331.43"),
        ("VII", 0, None),
    ],
)
def test_tabellare_share_by_training_year(
    level: str, months: int, gross: str | None
) -> None:
    """The tabellare is reduced only in the first six permissible levels."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="formazione-professionale",
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            contract_type=Apprentice(months, hired_on_unemployment_benefit=False),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EMPLOYER,
        facts=PeriodFacts(),
    )
    if gross is None:
        with pytest.raises(OutOfScopeError):
            ENGINE.calculate_period(request)
    else:
        assert ENGINE.calculate_period(request).period_gross == Decimal(gross)
