"""Ordinary recognized injury under ANIA Art. 44 and Gas-acqua Art. 32."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision


def _injury(agreement: str, level: str) -> CalculationDecision:
    """Return the decision for three waiting days and one insured day."""
    result = regular_period(
        ccnl_id=agreement,
        level_code=level,
        month=7,
        events=(WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 10)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


@pytest.mark.census("assicurazioni-ania")
def test_ania_full_pay_without_advance() -> None:
    """EUR 2,170.82 / 26; INAIL uses /160 x 40/6 x 14/12 x 60%."""
    paid = _injury("assicurazioni-ania", "L4").inputs
    assert paid["carenza"] == Decimal("250.48")  # Three full quotas, was 150.29.
    assert paid["indemnity"] == Decimal("63.32")
    assert paid["integration"] == Decimal("20.17")  # 83.49 less 63.32, was zero.
    assert paid["indemnity_advanced"] == "no"


@pytest.mark.census("gas-acqua-utilitalia")
def test_gas_full_pay_with_advance() -> None:
    """EUR 2,504.52 / 26; INAIL uses /167 x 40/6 x 14/12 x 60%."""
    paid = _injury("gas-acqua-utilitalia", "5").inputs
    assert paid["carenza"] == Decimal("288.98")  # Three full quotas, was 173.39.
    assert paid["indemnity"] == Decimal("59.99")
    assert paid["integration"] == Decimal("36.34")  # 96.33 less 59.99, was zero.
    assert paid["indemnity_advanced"] == "yes"
