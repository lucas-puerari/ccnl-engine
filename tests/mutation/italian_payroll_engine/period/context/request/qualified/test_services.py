"""The month of the qualified worker, through an injury (Chimica affini PMI).

September 2026, three waiting days from the 8th, a twenty-fifth of the month each.
Level D, 2,267.00 at 9.49%, is 272.04, and 262.33 at the 6.14% of an apprentice.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from italian_payroll_engine.period.context.request.qualified.services import (
    qualified_chain,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run
from tests.mutation.italian_payroll_engine.period.context.request.month import (
    test_services as month_services,
)

_TRAINING = Apprentice(
    30, "professionalizzante_C_H", training_ends_on=date(2027, 2, 28)
)


def test_no_work_rules_has_no_qualified_chain() -> None:
    """An agreement without work rules has no injury comparison clause."""
    request, contract = month_services._date_context()
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"work_rules": None})
    )
    assert qualified_chain(request, contract, WorkerCategory.OPERAIO) is None


def test_qualified_chain_keeps_category_when_increments_differ() -> None:
    """A known postal category does not leave seniority category unresolved."""
    request, contract = month_services._postal_request()
    request = replace(request, contract_type=Apprentice(30))
    chimica_request = replace(
        request, ccnl_id="chimica-affini-pmi-unionchimica", level_code="D"
    )
    chimica = build_context(
        chimica_request, bundled_repository(), bundled_policies()
    ).contract
    # A custom agreement may combine the postal pay rules and the injury clause.
    work = contract.ccnl.work_rules
    assert work is not None
    chimica_work = chimica.ccnl.work_rules
    assert chimica_work is not None
    work = work.model_copy(update={"insured_absence": chimica_work.insured_absence})
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"work_rules": work})
    )
    chain = qualified_chain(request, contract, WorkerCategory.OPERAIO)
    assert chain is not None
    assert chain.seniority == Decimal(0)
    assert not chain.seniority_by_category


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("apprentice", "waiting"),
    [(_TRAINING, "262.33"), (None, "272.04")],
    ids=["apprentice", "qualified"],
)
def test_the_waiting_days_of_a_level_d(
    apprentice: Apprentice | None, waiting: str
) -> None:
    """The level the training leads to, with no increment for its months."""
    month = run(
        9,
        WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 10)),
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        hired=date(2024, 3, 1) if apprentice else date(2026, 4, 1),
        apprentice=apprentice,
        category=WorkerCategory.OPERAIO,
    )

    assert paid(month, "_evt0_crnz") == Decimal(waiting)


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_a_clause_that_does_not_compare_keeps_his_own_pay() -> None:
    """Federmeccanica: the waiting days are of the pay of the training."""
    training = Apprentice(5, "professionalizzante_36")
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 10))
    month = run(9, injury, hired=date(2025, 4, 1), apprentice=training)

    assert paid(month, "_evt0_crnz") == paid(month, "_evt0_abs")
