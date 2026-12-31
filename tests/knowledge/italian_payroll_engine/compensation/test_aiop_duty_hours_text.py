"""Private healthcare Art. 16 pays the actual exceptional higher-duty hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    LevelHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_exceptional_hours_pay_the_difference_not_the_full_hour() -> None:
    """EUR 1,803.61 plus 16 x (1,953.87 - 1,803.61) / 156 = 1,819.02."""
    result = commercio_run(
        ccnl_id="sanita-privata-aiop-aris",
        level_code="C",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        facts=PeriodFacts(
            ordinary_hours_worked=ContributableHours(
                Decimal(156), at_levels=(LevelHours("D", Decimal(16)),)
            )
        ),
    )
    assert result.period_gross == Decimal("1819.02")
    (premium,) = (
        i.amount for i in result.pay_items if "HIGHER_DUTY_HOURS" in i.item_id
    )
    assert premium == Decimal("15.41")
