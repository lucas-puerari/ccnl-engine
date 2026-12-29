"""Art. 53(a), 2014 agreement, PDF p. 51: contractual pay follows hours.

Wood D January 2026 has a printed monthly minimum of EUR 1,639.71.
At 20 rather than 40 hours a week the half-rate is EUR 819.855,
rounded to EUR 819.86. This is the ordinary base, not an extra payment.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_part_time_base_salary_is_proportional() -> None:
    """One-half of the published full-time minimum, rounded to cents."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    assert any(
        item.item_id.startswith("base_salary") and item.amount == Decimal("819.86")
        for item in result.pay_items
    )
