"""Commercio Confcommercio art. 217, the tranches of the 2024 renewal.

The 2026 text (PDF p. 227) adds to the tabular minimum, by level: on 1
November 2025, on 1 November 2026 and on 1 February 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_LEVELS = {level.code: level for level in load_ccnl("commercio-confcommercio").levels}
_DATES = (date(2025, 10, 1), date(2025, 11, 1), date(2026, 11, 1), date(2027, 2, 1))
_TRANCHES = {
    "Q": ("60.76", "60.76", "69.44"),
    "1": ("54.74", "54.74", "62.56"),
    "2": ("47.35", "47.35", "54.11"),
    "3": ("40.47", "40.47", "46.25"),
    "4": ("35.00", "35.00", "40.00"),
    "5": ("31.62", "31.62", "36.14"),
    "6": ("28.39", "28.39", "32.44"),
    "7": ("24.31", "24.31", "27.78"),
}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("level", "tranches"), sorted(_TRANCHES.items()))
def test_the_tranches_of_art_217(level: str, tranches: tuple[str, ...]) -> None:
    """Each tranche is the step of the minimum on its date."""
    series = _LEVELS[level].base_salary
    values = [series.value_at(day) for day in _DATES]

    steps = [values[i + 1] - values[i] for i in range(len(tranches))]
    assert steps == [Decimal(t) for t in tranches]


#: Paga base of Tab. I (from November 2025) and Tab. L (from November 2026),
#: PDF p. 487.
_TABLES = {
    "Q": ("2183.09", "2243.85"),
    "1": ("1966.54", "2021.28"),
    "2": ("1701.04", "1748.39"),
    "3": ("1453.94", "1494.41"),
    "4": ("1257.46", "1292.46"),
    "5": ("1136.07", "1167.69"),
    "6": ("1019.94", "1048.33"),
    "7": ("873.22", "897.53"),
    "OV1": ("1187.00", "1220.04"),
    "OV2": ("994.96", "1022.70"),
}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("level", "amounts"), sorted(_TABLES.items()))
def test_the_paga_base_of_tables_i_and_l(level: str, amounts: tuple[str, str]) -> None:
    """The paga base of November 2025 and of November 2026."""
    series = _LEVELS[level].base_salary

    assert series.value_at(date(2026, 6, 1)) == Decimal(amounts[0])
    assert series.value_at(date(2026, 12, 1)) == Decimal(amounts[1])
