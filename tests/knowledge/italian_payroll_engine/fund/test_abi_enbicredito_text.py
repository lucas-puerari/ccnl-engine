"""Signed ABI Appendix 3 cc. 1-2, PDF p. 337."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def test_enbicredito_charges_one_euro_to_the_employer_only_when_named() -> None:
    """One eligible head on a certified call costs EUR 1; otherwise EUR 0."""
    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 20),
        employment=Employment(
            ccnl_id="bancari-abi",
            level_code="3A1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            pension_fund=NoPensionFund(),
        ),
        employer=EMPLOYER,
        facts=PeriodFacts(),
    )
    for funds in (
        None,
        frozenset({"prosolidar"}),
        frozenset({"prosolidar", "enbicredito"}),
    ):
        result = ENGINE.calculate_period(
            replace(request, employer=replace(EMPLOYER, contractual_funds=funds))
        )
        items = [item for item in result.pay_items if "enbicredito" in item.item_id]
        if funds and "enbicredito" in funds:
            assert len(items) == 1
            assert items[0].item_id.endswith("_er")
            assert items[0].amount == Decimal("1.00")
        else:
            assert not items
