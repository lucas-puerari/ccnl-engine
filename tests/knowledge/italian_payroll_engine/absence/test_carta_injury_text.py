"""Carta injury, including the apprentice clause of the signed text."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "carta-cartone-assocarta"
pytestmark = pytest.mark.census("carta-cartone-assocarta")


@pytest.mark.parametrize(
    ("category", "contract", "advance", "clause", "amounts"),
    [
        (
            WorkerCategory.OPERAIO,
            Permanent(),
            "yes",
            "Art. 70(b)",
            ("214.05", "46.47", "20.01"),
        ),
        (
            WorkerCategory.IMPIEGATO,
            Permanent(),
            "no",
            "Art. 91",
            ("214.05", "46.47", "20.01"),
        ),
        (
            WorkerCategory.OPERAIO,
            Apprentice(0, "triennale"),
            "no",
            "Apprenticeship",
            ("149.84", "32.53", "15.28"),
        ),
    ],
    ids=["manual", "clerical", "apprentice"],
)
def test_net_target_and_manual_advance(
    category: WorkerCategory,
    contract: Permanent | Apprentice,
    advance: str,
    clause: str,
    amounts: tuple[str, str, str],
) -> None:
    """EUR 1,855.11 /26 = EUR 71.35; waiting increases from 128.43 to 214.05.

    INAIL: EUR 1,855.11 /173 x 40/6 x 13/12 x 60% = EUR 46.47.
    Net target: 71.35 x 0.9051 = 64.58, so the gross employer shortfall
    is (64.58 - 46.47) / 0.9051 = EUR 20.01 instead of zero.
    Apprentice: 70% x 1,855.11 gives 1,298.58. Waiting is 3/26 of
    that, or 149.84. INAIL gives 32.53 on the same formula, leaving
    a gross shortfall of 15.28 at the run's contribution-net basis.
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
            contract_type=contract,
            pension_fund=NoPensionFund(),
        ),
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.source is not None
    assert decision.source.section == clause
    assert decision.inputs["carenza"] == Decimal(amounts[0])
    assert decision.inputs["indemnity"] == Decimal(amounts[1])
    assert decision.inputs["integration"] == Decimal(amounts[2])
    assert decision.inputs["indemnity_advanced"] == advance
    assert any(item.item_id.endswith("_inail") for item in result.pay_items) == (
        advance == "yes"
    )
