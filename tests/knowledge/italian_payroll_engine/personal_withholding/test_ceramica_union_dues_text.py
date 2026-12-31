"""Ceramica Art. 18 (signed 2014 text, PDF p. 44): December minimum and IPO."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "ceramica-industria-confindustria"


@pytest.mark.census("ceramica-industria-confindustria")
@pytest.mark.parametrize(
    ("kind", "expected"), [("regular", "19.35"), ("thirteenth", "0")]
)
def test_dues_use_prior_december_on_regular_pay(kind: str, expected: str) -> None:
    """December 2025 D2: (1875.08 + 60.13) x 1% = 19.35, even after July."""
    plain = run(kind, 7, ccnl=_AGREEMENT, employment={"level_code": "D2"})
    dues = run(
        kind,
        7,
        ccnl=_AGREEMENT,
        employment={"level_code": "D2", "union_dues_from": date(2026, 1, 1)},
    )
    assert dues.period_gross == plain.period_gross
    assert plain.period_net - dues.period_net == Decimal(expected)
