"""Uniontessile art. 63 and Protocol 1 point 6 (2013 PDF pp. 89, 256-257)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import HomeWorkFacts, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "tessile-pmi-uniontessile"
pytestmark = pytest.mark.census("tessile-pmi-uniontessile")


def test_confirmed_injury_waiting_and_net_topup() -> None:
    """Three quotas at 1,962.56/26; one insured quota less grossed-up INAIL."""
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment={"category": WorkerCategory.OPERAIO},
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),),
    )
    (decision,) = [
        item for item in result.decisions if item.capability == "workplace_injury"
    ]
    # Waiting: 3 x 1,962.56/26 = 226.45. Insured day: 75.48 - 49.16/0.9051 = 21.17.
    assert decision.inputs["carenza"] == Decimal("226.45")
    assert decision.inputs["indemnity"] == Decimal("49.16")
    assert decision.inputs["integration"] == Decimal("21.17")
    assert decision.inputs["indemnity_advanced"] == "no"


def test_home_work_shares() -> None:
    """On EUR 1,000 tariff, 22%, 2% and 0.50% are EUR 220, 20 and 5."""
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        employment={
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset({"home_worker"}),
        },
        facts={"home_work": HomeWorkFacts(Decimal(1000)), "presence_days": 15},
    )
    assert amount(result, "home_work_indirect_2026-03-regular") == Decimal("220.00")
    assert amount(result, "home_work_expenses_2026-03-regular") == Decimal("20.00")
    assert amount(result, "home_work_incapacity_2026-03-regular") == Decimal("5.00")
    assert result.period_gross == Decimal("1245.00")
    (tfr,) = [item for item in result.decisions if item.capability == "tfr"]
    # TFR substitute: 1,000 x 7.4% = 74.00 before the statutory IVS deduction.
    assert tfr.inputs["quota"] == Decimal("74.00")
    assert tfr.amount == Decimal("67.77")
