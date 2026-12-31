"""Carta Arts. 70(b) and 91, provisionally read from the IPSOA text."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "carta-cartone-assocarta"
pytestmark = pytest.mark.census("carta-cartone-assocarta")


@pytest.mark.parametrize(
    ("category", "advance", "clause"),
    [
        (WorkerCategory.OPERAIO, "yes", "Art. 70(b)"),
        (WorkerCategory.IMPIEGATO, "no", "Art. 91"),
    ],
    ids=["manual", "clerical"],
)
def test_net_target_and_manual_advance(
    category: WorkerCategory, advance: str, clause: str
) -> None:
    """EUR 1,855.11 /26 = EUR 71.35; waiting increases from 128.43 to 214.05.

    INAIL: EUR 1,855.11 /173 x 40/6 x 13/12 x 60% = EUR 46.47.
    Net target: 71.35 x 0.9051 = 64.58, so the gross employer shortfall
    is (64.58 - 46.47) / 0.9051 = EUR 20.01 instead of zero.
    """
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    assert work.insured_absence.injury.provenance.status == "assumed"
    assert (
        work.injury_rules_by_category[WorkerCategory.OPERAIO].provenance.status
        == "assumed"
    )
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="C1",
            category=category,
            seniority=new_hire(2026),
            roles=frozenset(),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.source is not None
    assert decision.source.section == clause
    assert decision.inputs["carenza"] == Decimal("214.05")
    assert decision.inputs["indemnity"] == Decimal("46.47")
    assert decision.inputs["integration"] == Decimal("20.01")
    assert decision.inputs["indemnity_advanced"] == advance
    assert any(item.item_id.endswith("_inail") for item in result.pay_items) == (
        advance == "yes"
    )
