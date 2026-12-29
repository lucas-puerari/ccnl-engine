"""2023 renewal p. 38 and 2024 p. 2: minima before the June tranche."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import (
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("level", "before", "increment", "tax"),
    [
        ("6", "1108.06", "242.38", "12.12"),
        ("5", "1261.87", "188.57", "9.43"),
        ("4", "1328.88", "200.00", "10.00"),
        ("3", "1483.31", "240.00", "12.00"),
        ("2", "1660.38", "285.71", "14.29"),
        ("1", "1772.60", "314.29", "15.71"),
        ("Q", "2049.03", "385.71", "19.29"),
    ],
)
def test_five_percent_tax_on_signed_2024_increments(
    level: str, before: str, increment: str, tax: str
) -> None:
    """2023 p. 38 minima; 2024 p. 2 raised pay. Tax the difference at 5%."""
    result = regular_period(
        month=12,
        employment=Employment(
            contract_type=Permanent(),
            ccnl_id="vigilanza-privata-assiv",
            level_code=level,
            category=WorkerCategory.QUADRO if level == "Q" else WorkerCategory.OPERAIO,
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
    assert decisions[0].inputs["pre_renewal_minimum"] == Decimal(before)
    assert decisions[0].inputs["increment"] == Decimal(increment)
    assert decisions[0].amount == Decimal(tax)
