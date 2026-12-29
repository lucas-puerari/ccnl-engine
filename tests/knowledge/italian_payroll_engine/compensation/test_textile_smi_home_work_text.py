"""Allegato A, point 5, signed 2022 PDF p. 200: home-work tariff shares.

On EUR 1,000 earned from a locally agreed tariff, point 5(a) substitutes
Christmas, leave and holidays with 22% = EUR 220. Point 5(c) refunds
machines and premises at 2% = EUR 20. Point 5(b) reserves 7.4% = EUR 74
as a TFR substitute, plus EUR 5 for incapacity. The 0.5% TFR deduction
on EUR 1,245 (EUR 1,000 + EUR 220 + EUR 20 + EUR 5) is EUR 6.225;
the payroll cents rounding leaves EUR 67.77 of the EUR 74 reserve. No
national minimum piecework gain is stated in this annex.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("item", "amount"),
    [
        ("base_salary", Decimal("1000.00")),
        ("allowance_home_work_indirect", Decimal("220.00")),
        ("allowance_home_work_expenses", Decimal("20.00")),
        ("tfr", Decimal("67.77")),
    ],
    ids=["tariff", "indirect-22", "expenses-2", "tfr-7-4-net-deduction"],
)
def test_the_tariff_percentages(item: str, amount: Decimal) -> None:
    """The local tariff yields EUR 1,000; none of the shares uses monthly ERN."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
    )
    assert [i.amount for i in result.pay_items if i.item_id.startswith(item)] == [
        amount
    ]
