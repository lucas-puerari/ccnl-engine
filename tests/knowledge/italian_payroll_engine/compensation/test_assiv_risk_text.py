"""2013 art. 108, PDF pp. 74-75: daily GPG risk pay by assignment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("role", "code", "daily", "total"),
    [
        ("rischio_fisso", "RISCHIO_FISSO", "0.65", "6.50"),
        ("rischio_strada", "RISCHIO_STRADA", "3.12", "31.20"),
    ],
)
def test_ten_days_of_risk(role: str, code: str, daily: str, total: str) -> None:
    """Ten worked days pay ten times the signed daily risk amount, not monthly."""
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({role}),
        facts=PeriodFacts(presence_days=10),
    )
    assert Decimal(daily) * 10 == Decimal(total)
    assert amounts(result, f"allowance_{code}") == [Decimal(total)]
    assert result.period_gross == Decimal("1468.88") + Decimal(total)
