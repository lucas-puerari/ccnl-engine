"""2024 signed renewal p. 2: the level 4 minimum before the June tranche."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Employment, Headcount
from ccnl_engine.inputs import (
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_five_percent_tax_on_signed_2024_increments() -> None:
    """2024 p. 2: 1353.88 - 25 = 1328.88; December 1528.88 - 1328.88 = 200, 5% = 10."""
    result = regular_period(
        month=12,
        employment=Employment(
            contract_type=Permanent(),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            category=WorkerCategory.OPERAIO,
            seniority=new_hire(),
            sector=EmploymentSector.PRIVATE,
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(25_000)),
    )
    decisions = [
        decision
        for decision in result.decisions
        if decision.capability == "rinnovo_substitute_tax"
        and decision.inputs.get("paid_in") == "minimum"
    ]
    assert len(decisions) == 1
    assert decisions[0].inputs["pre_renewal_minimum"] == Decimal("1328.88")
    assert decisions[0].inputs["increment"] == Decimal("200.00")
    assert decisions[0].amount == Decimal("10.00")
