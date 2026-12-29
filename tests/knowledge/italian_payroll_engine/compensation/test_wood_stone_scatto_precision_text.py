"""2024 signed renewal art. 45, PDF pp. 4-5, seven wood step amounts.

Two newly earned D steps add EUR 28.592 (EUR 28.59 after rounding),
not EUR 28.60 from two prematurely rounded EUR 14.30 steps. This checks
published step values, not the unresolved pre-2025 transition.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_steps_keep_the_published_three_decimal_precision() -> None:
    """Art. 45: the seven values from AS through E, in EUR per step."""
    increments = load_ccnl(
        "legno-lapidei-artigianato-confartigianato"
    ).parameters.seniority_increments
    assert increments is not None
    for level, amount in {
        "AS": "20.494",
        "A": "18.944",
        "B": "16.879",
        "CS": "16.181",
        "C": "15.329",
        "D": "14.296",
        "E": "13.522",
    }.items():
        assert increments.amount_by_level[level].value_at(date(2026, 1, 1)) == Decimal(
            amount
        )
