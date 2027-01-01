"""Edilizia ANCE impiegati, Artt. 47 and 52: the special allowances.

Level 3, March 2026: minimo 1,452.56 and ex contingenza 519.16, 1,971.72.
Art. 47: 25% of them and of the premio di produzione; Art. 52: the
compressed-air caisson percentages of the operai (Art. 20 C) on the Art. 44
elements 1-6 and 8, and 25.82 a month in a tunnel, absorbed by the
absorbable superminimi.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


def _run(roles: frozenset[str], *elements: IndividualElement) -> dict[str, Decimal]:
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=roles,
            individual_elements=elements,
        ),
        month=3,
    )
    return {
        i.item_id.removeprefix("allowance_").split("_2026")[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_")
    }


@pytest.mark.parametrize(
    ("elements", "expected"),
    [
        ((), "25.82"),
        (
            (IndividualElement("superminimo", Decimal(10), True, date(2026, 3, 1)),),
            "15.82",
        ),
        ((IndividualElement("superminimo_merito", Decimal(10)),), "25.82"),
    ],
    ids=["whole", "absorbable", "merit"],
)
def test_the_tunnel_allowance_and_its_absorption(
    elements: tuple[IndividualElement, ...], expected: str
) -> None:
    """25.82 less an absorbable superminimo of 10; a merit one keeps it whole."""
    paid = _run(frozenset({"lavori_galleria"}), *elements)

    assert paid["GALLERIA"] == Decimal(expected)


def test_the_directive_allowance_is_paid_whole_beside_a_superminimo() -> None:
    """The deduction lowers the superminimo the employer states, not the 492.93."""
    paid = _run(
        frozenset({"direttivo_senza_limitazione_orario"}),
        IndividualElement("superminimo", Decimal(100), True, date(2026, 3, 1)),
    )

    assert paid["DIRETTIVO"] == Decimal("492.93")
    assert paid["superminimo"] == Decimal("100.00")


@pytest.mark.parametrize(
    "roles",
    [
        frozenset(),
        frozenset({"cassone_fino_10_metri"}),
        frozenset({"cash_handler_with_error_liability"}),
        frozenset({"direttivo_senza_limitazione_orario", "lavori_galleria"}),
    ],
    ids=["none", "caisson", "cash", "directive_tunnel"],
)
def test_the_overtime_hour_keeps_the_art_44_elements(roles: frozenset[str]) -> None:
    """Art. 54: (1,452.56 + 519.16 + 10.33) / 173 x 1.35 = 15.47, any role."""
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance-impiegati",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=roles,
        ),
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(1)),),
    )
    (item,) = [i for i in result.pay_items if "evt0" in i.item_id]

    assert item.amount == Decimal("15.47")
