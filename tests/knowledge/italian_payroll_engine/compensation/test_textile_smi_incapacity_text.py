"""Annex A point 5(a), signed 2022 PDF p. 200: home-work incapacity share.

A EUR 1,000 full-piecework tariff pays a separate EUR 1,000 x 0.005 = EUR 5
in addition to the EUR 220 substitute for thirteenth, ferie and holidays.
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


def test_a_home_worker_receives_the_flat_incapacity_share() -> None:
    """The signed half percent is distinct from the 22% indirect share."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("allowance_home_work_incapacity")
    ] == [Decimal("5.00")]
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("allowance_home_work_indirect")
    ] == [Decimal("220.00")]
