"""Caller-selected all-inclusive hourly pay of short-engagement workers.

Art. 155(3) replacement table, 2024 renewal p. 44: level 5 from May 2026
is 14.85 an hour. Five hours give 5 x 14.85 = 74.25; without the
caller-stated role the normal monthly minimum applies instead.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    NoPensionFund,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario


@pytest.mark.parametrize(
    "slug",
    ["turismo-federalberghi-alberghi-minori", "turismo-federalberghi"],
)
def test_five_hours_of_a_caller_selected_extra(slug: str) -> None:
    """Level 5: 5 x 14.85 = 74.25, instead of monthly pay prorated by 172."""
    worker = Employment(
        ccnl_id=slug,
        level_code="5",
        contract_type=FixedTerm(),
        seniority=new_hire(2026),
        pension_fund=NoPensionFund(),
        roles=frozenset({"extra"}),
    )
    hours = ContributableHours(Decimal(5), services=(Decimal(5),))
    extra = regular_period(
        employment=worker,
        year=2026,
        month=5,
        ordinary_hours_worked=hours,
    )
    ordinary = regular_period(
        employment=replace(worker, roles=frozenset()),
        year=2026,
        month=5,
        ordinary_hours_worked=hours,
    )
    assert sum(
        (item.amount for item in extra.pay_items if item.kind == "base_salary_earning"),
        Decimal(0),
    ) == Decimal("74.25")
    assert extra.period_gross == Decimal("74.25")
    assert ordinary.period_gross != extra.period_gross
