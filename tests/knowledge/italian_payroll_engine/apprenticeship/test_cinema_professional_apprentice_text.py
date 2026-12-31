"""Cinema Art. 21 classification across both professional apprenticeship routes."""

from __future__ import annotations

from datetime import date, timedelta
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


@pytest.mark.census("cinema-audiovisivi-industria")
@pytest.mark.parametrize(
    ("level", "months", "track", "gross"),
    [
        ("2", 0, None, "1309.54"),
        ("2", 17, None, "1309.54"),
        ("2", 18, None, "1462.13"),
        ("3", 0, None, None),
        ("3", 0, "professional_first_period", "1309.54"),
        ("3", 12, "professional_second_period", "1462.13"),
    ],
    ids=["2-0-1309.54", "2-17-1309.54", "2-18-1462.13", "3-0-None", "first", "second"],
)
def test_only_the_single_period_has_a_sourced_pay_date(
    level: str, months: int, track: str | None, gross: str | None
) -> None:
    """Level 2 has one stage; level 3 requires the stage stated by the employer."""
    year, month = divmod(2026 * 12 + 6 - months, 12)
    hired = date(year, month + 1, 1)
    end_year, end_month = divmod(year * 12 + month + 18, 12)
    end = date(end_year, end_month + 1, 1) - timedelta(days=1)
    request = PeriodInput(
        run=PayrollRun.regular(2026, 7),
        payment_date=date(2026, 7, 27),
        employment=Employment(
            ccnl_id="cinema-audiovisivi-industria",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            contract_type=Apprentice(
                months,
                track=track,
                training_ends_on=end,
                hired_on_unemployment_benefit=False,
            ),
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
