"""Uniontessile Art. 31 caps confirmed pay while lower contributions last."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-pmi-uniontessile")


@pytest.mark.parametrize(
    ("month", "expected"),
    [(9, Decimal("1699.25")), (10, Decimal("1769.37"))],
    ids=["last_reduced_month", "ordinary_rates"],
)
def test_confirmed_net_cap(month: int, expected: Decimal) -> None:
    """September: 1,762.14 x (1 - 9.49%) / (1 - 6.14%) = 1,699.25.

    October: no cap, and the 7.23 seniority increment makes 1,769.37.
    """
    result = commercio_run(
        ccnl_id="tessile-pmi-uniontessile",
        level_code="2",
        category=WorkerCategory.OPERAIO,
        month=month,
        employment_period=EmploymentPeriod(date(2024, 10, 1), None),
        contract_type=Apprentice(
            months_elapsed=24,
            hired_on_unemployment_benefit=False,
            training_ends_on=date(2025, 9, 30),
        ),
    )
    assert result.period_gross == expected
