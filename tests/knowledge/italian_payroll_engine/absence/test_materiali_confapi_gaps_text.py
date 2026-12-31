"""Materiali Confapi, signed 2025 Art. 50, PDF pp. 143-144."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import Permanent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "materiali-costruzione-lapidei-confapi"
pytestmark = pytest.mark.census("materiali-costruzione-lapidei-confapi")


def _injury(category: WorkerCategory) -> CalculationDecision:
    result = regular_period(
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            category=category,
            contract_type=Permanent(),
        ),
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def test_lapidei_injury_waiting_and_net_target() -> None:
    """3 x EUR 2106.58/26 = EUR 243.07; net top-up before the 12-month cap."""
    injury = _injury(WorkerCategory.OPERAIO)
    assert injury.inputs["carenza"] == Decimal("243.07")
    # EUR 2106.58 / 174 x 40/6 x 13/12 x 60% = EUR 52.46, grossed up against 81.02.
    assert injury.inputs["indemnity"] == Decimal("52.46")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("23.07")
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    last = work.injury_rules_by_category[WorkerCategory.OPERAIO].integration_bands[-1]
    assert (last.month_from, last.rate) == (12, Decimal(0))


def test_the_clause_names_operai_only() -> None:
    """A clerk has statutory waiting pay: 3 x EUR 2106.58/26 x 60% = EUR 145.84."""
    injury = _injury(WorkerCategory.IMPIEGATO)
    assert injury.inputs["carenza"] == Decimal("145.84")
    assert injury.inputs["integration"] == Decimal(0)
