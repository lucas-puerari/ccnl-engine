"""Edilizia ANCE Art. 76: the indennità di funzione of the quadri.

'140 euro mensili con assorbimento dell'eventuale superminimo individuale
fino a concorrenza del 50% dell'importo predetto': a superminimo of 30
leaves 110, one of 100 leaves the 70 the absorption cannot take.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.parametrize(
    ("superminimo", "allowance"),
    [
        (Decimal(0), Decimal("140.00")),
        (Decimal(30), Decimal("110.00")),
        (Decimal(100), Decimal("70.00")),
    ],
    ids=["none", "partial", "capped"],
)
def test_the_superminimo_absorbs_up_to_half(
    superminimo: Decimal, allowance: Decimal
) -> None:
    """Level 7 quadro, March 2026."""
    elements = (IndividualElement("superminimo", superminimo),) if superminimo else ()
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="7",
            category=WorkerCategory.QUADRO,
            seniority=SeniorityFact.since(
                date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=frozenset({"quadro"}),
            individual_elements=elements,
        ),
        month=3,
    )
    (item,) = [
        i for i in result.pay_items if i.item_id.startswith("allowance_QUADRI_FUNZIONE")
    ]

    assert item.amount == allowance
