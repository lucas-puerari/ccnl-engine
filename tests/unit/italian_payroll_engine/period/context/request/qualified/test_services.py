"""The month of the qualified worker, through an injury (Chimica affini PMI).

September 2026, three waiting days from the 8th, a twenty-fifth of the month each.
Level D, 2,267.00 at 9.49%, is 272.04, and 262.33 at the 6.14% of an apprentice.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from italian_payroll_engine.period.context.request.qualified.services import (
    qualified_chain,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.unit.italian_payroll_engine.period.context.request.month import (
    test_services as month_services,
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
