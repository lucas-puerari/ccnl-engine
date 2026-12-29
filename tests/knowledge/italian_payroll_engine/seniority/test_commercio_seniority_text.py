"""Commercio Confcommercio art. 209, the scatti in the 2026 text (PDF p. 222).

Ten triennial scatti of a fixed amount by level, from 1 January 1990:
Quadri 25.46, I 24.84, II 22.83, III 21.95, IV 20.66, V 20.30, VI 19.73,
VII 19.47.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_INCREMENTS = load_ccnl("commercio-confcommercio").parameters.seniority_increments
_AMOUNTS = {
    "Q": "25.46",
    "1": "24.84",
    "2": "22.83",
    "3": "21.95",
    "4": "20.66",
    "5": "20.30",
    "6": "19.73",
    "7": "19.47",
}


@pytest.mark.census("commercio-confcommercio")
def test_ten_triennial_scatti() -> None:
    """'il personale ha diritto a dieci scatti triennali'."""
    assert _INCREMENTS is not None
    assert (_INCREMENTS.cadence_months, _INCREMENTS.maximum_count) == (36, 10)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("level", "amount"), sorted(_AMOUNTS.items()))
def test_the_amount_of_each_level(level: str, amount: str) -> None:
    """The table of art. 209, in force in 2026."""
    assert _INCREMENTS is not None
    series = _INCREMENTS.amount_by_level[level]

    assert series.value_at(date(2026, 6, 1)) == Decimal(amount)
