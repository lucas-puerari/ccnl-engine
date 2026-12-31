"""SNEBI Art. 40 uses profile steps rather than individual pay parameters."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(("months", "gross"), [(11, "1641.56"), (12, "1779.63")])
def test_specialized_worker_profile(months: int, gross: str) -> None:
    """The one-year path trains at D107 and qualifies at D116."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    result = commercio_run(
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code="D116",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(year, month + 1, 1)),
        contract_type=Apprentice(
            months, suspension_days=(), hired_on_unemployment_benefit=False
        ),
    )
    assert result.period_gross == Decimal(gross)
