"""Logistica art. 17, the scatti of the testo unico (p. 41, page image).

Five biennial scatti of a fixed amount by level ("al compimento di ogni
biennio di anzianità e fino ad un massimo di 5 bienni").  The c. 2 table:

- personale non viaggiante: Quadri 30.99, 1° 29.44, 2° 26.86, 3° Super 24.79,
  3° 24.27, 4° 23.24, 4°J 22.34, 5° 22.21, 6° 20.66, 6°J 18.78;
- personale viaggiante: C3, B3, A3 24.79; F2, E2, D2 24.27; H1 23.24;
  G1 23.14; I 22.18; L 21.62 (the bundle splits I and L by weekly hours,
  each at the same amount).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_IN_FORCE = date(2025, 6, 1)
_STAFF = {
    "Q": "30.99",
    "1": "29.44",
    "2": "26.86",
    "3S": "24.79",
    "3": "24.27",
    "4": "23.24",
    "4J": "22.34",
    "5": "22.21",
    "6": "20.66",
    "6J": "18.78",
}
_TRAVEL = {
    "C3": "24.79",
    "B3": "24.79",
    "A3": "24.79",
    "F2": "24.27",
    "E2": "24.27",
    "D2": "24.27",
    "H1": "23.24",
    "G1": "23.14",
    "I110": "22.18",
    "I116": "22.18",
    "L110": "21.62",
    "L116": "21.62",
    "L119": "21.62",
}
_CASES = [
    *[("logistica-trasporto-confetra", lv, a) for lv, a in _STAFF.items()],
    *[("logistica-trasporto-confetra-viaggiante", lv, a) for lv, a in _TRAVEL.items()],
]


@pytest.mark.parametrize(
    "ccnl",
    ["logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante"],
    ids=["logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante"],
)
def test_five_biennial_scatti(ccnl: str) -> None:
    """Art. 17 c. 1: every biennium, up to five."""
    increments = load_ccnl(ccnl).parameters.seniority_increments
    assert (increments.cadence_months, increments.maximum_count) == (24, 5)


@pytest.mark.parametrize(
    ("ccnl", "level", "amount"),
    _CASES,
    ids=[f"{c}-{lv}" for c, lv, _ in _CASES],
)
def test_the_amount_of_each_level(ccnl: str, level: str, amount: str) -> None:
    """Art. 17 c. 2, the two tables."""
    series = load_ccnl(ccnl).parameters.seniority_increments.amount_by_level[level]
    assert series.value_at(_IN_FORCE) == Decimal(amount)
