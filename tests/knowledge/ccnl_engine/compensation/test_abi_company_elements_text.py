"""Signed ABI arts. 29 (p. 56), 50 c. 6 (pp. 125-126), 91 c. 6 (p. 224).

These amounts come from an existing company agreement or personal entitlement,
not from the national table. The caller supplies the monthly individual amount.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.compensation.individual.inputs import IndividualElement
from ccnl_engine.inputs import NoPensionFund, Permanent, SeniorityFact, SenioritySource
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def _pay(*elements: IndividualElement) -> Decimal:
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        roles=frozenset(),
        seniority=SeniorityFact.since(
            date(1998, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        individual_elements=elements,
        tfr_treasury_fund=False,
    )
    return regular_period(employment=employment, month=6).period_gross


@pytest.mark.parametrize(
    ("code", "monthly"),
    [
        ("ex_premio_rendimento", "75"),
        ("precrisis_company_share", "40"),
        ("company_key_role", "120"),
    ],
)
def test_the_agreed_monthly_element_is_paid(code: str, monthly: str) -> None:
    """For example, 75.00 preserved at 3A1 increases gross by 75.00."""
    element = IndividualElement(code=code, monthly=Decimal(monthly))
    assert _pay(element) - _pay() == Decimal(monthly)


def test_a_company_precrisis_reduction_uses_the_agreed_smaller_share() -> None:
    """Art. 29: a company share reduced from 75 to 40 loses 35 monthly."""
    before = IndividualElement("precrisis_company_share", Decimal(75))
    after = IndividualElement("precrisis_company_share", Decimal(40))
    assert _pay(before) - _pay(after) == Decimal(35)
