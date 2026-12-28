"""Allegato A, points 4 and 7, signed 2022 PDF pp. 199-201.

At level 3 in 2026 the inside hourly wage is EUR 1,853.17 / 173.
For sixty measured minutes at an attested 4.13% piecework share the
pay is EUR 11.15; an attested EUR 8 daily accessory adds EUR 1 for
sixty minutes (8 / 480 * 60), giving EUR 12.15. Two indispensable
night hours add 2 * 1,853.17 / 173 * 44% = EUR 9.43; two
indispensable holiday hours add 2 * 1,853.17 / 173 * 38% = EUR 8.14.
The 22% substitute is additionally payable on the total tariff earnings.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PeriodFacts
from ccnl_engine.inputs import EmploymentPeriod, HomeWorkFacts, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("facts", "expected"),
    [
        (
            HomeWorkFacts(
                Decimal(0),
                tariff_minutes=Decimal(60),
                piecework_share=Decimal("0.0413"),
            ),
            Decimal("11.15"),
        ),
        (
            HomeWorkFacts(
                Decimal(0),
                tariff_minutes=Decimal(60),
                piecework_share=Decimal("0.0413"),
                daily_ancillary=Decimal(8),
            ),
            Decimal("12.15"),
        ),
        (HomeWorkFacts(Decimal(100), night_hours=Decimal(2)), Decimal("109.43")),
        (HomeWorkFacts(Decimal(100), holiday_hours=Decimal(2)), Decimal("108.14")),
    ],
    ids=["minute-rate", "expense-divisor-480", "night-22-to-6", "holiday"],
)
def test_home_worker_tariff_and_indispensable_premiums(
    facts: HomeWorkFacts, expected: Decimal
) -> None:
    """The caller attests the tariff share and indispensable hours."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=facts),
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ] == [expected]
