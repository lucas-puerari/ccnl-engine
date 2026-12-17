"""Pubblici esercizi FIPE art. 161, the pay tables of the 2024 renewal.

Accordo integrativo of 26 June 2024, pp. 1-2: "Totale" of each level, paga
base nazionale and contingenza, by tranche.  The bundle holds the totals.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_LEVELS = {lv.code: lv for lv in load_ccnl("pubblici-esercizi-fipe-angem").levels}
_ORDER = ("Qa", "Qb", "1", "2", "3", "4", "5", "6s", "6", "7")
_TABLES = {
    date(2024, 6, 1): "2331.41 2152.82 2000.05 1821.48 1713.55 1612.69 1507.63 1446.72 "
    "1425.05 1330.48",
    date(2026, 6, 1): "2462.96 2271.61 2107.68 1916.35 1800.73 1692.69 1580.09 1514.83 "
    "1491.57 1390.20",
    date(2027, 6, 1): "2512.30 2316.16 2148.04 1951.92 1833.42 1722.69 1607.26 1540.37 "
    "1516.52 1412.59",
    date(
        2027, 12, 1
    ): "2578.07 2375.56 2201.85 1999.36 1877.00 1762.69 1643.50 1574.42 "
    "1549.78 1442.45",
}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("day", sorted(_TABLES), ids=lambda d: d.isoformat())
def test_the_totals_of_art_161(day: date) -> None:
    """Every level, paga base and contingenza together, from each tranche."""
    totals = dict(zip(_ORDER, map(Decimal, _TABLES[day].split()), strict=True))

    assert {code: _LEVELS[code].base_salary.value_at(day) for code in _ORDER} == totals


_MINORI = {
    date(2024, 6, 1): "2325.73 2147.66 1994.89 1817.09 1709.68 1609.33 1504.53 1443.88 "
    "1422.21 1327.90",
    date(2025, 6, 1): "2391.51 2207.06 2048.71 1864.53 1753.27 1649.33 1540.76 1477.93 "
    "1455.47 1357.76",
}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("day", sorted(_MINORI), ids=lambda d: d.isoformat())
def test_the_aziende_minori_of_art_162(day: date) -> None:
    """The reduced paga base, from 5.68 EUR less at Qa to 2.58 at level 7 (p. 4)."""
    totals = dict(zip(_ORDER, map(Decimal, _MINORI[day].split()), strict=True))

    assert {
        code: _LEVELS[code].base_salary_by_subsector["aziende_minori"].value_at(day)
        for code in _ORDER
    } == totals


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_function_allowance_of_art_154() -> None:
    """75 EUR a month for the Quadri A, 70 for the Quadri B (2018 text)."""
    day = date(2026, 6, 1)
    amounts = {
        code: [
            (a.code, a.monthly.value_at(day)) for a in _LEVELS[code].fixed_allowances
        ]
        for code in ("Qa", "Qb", "1")
    }

    assert amounts == {
        "Qa": [("IND_FUN", Decimal(75))],
        "Qb": [("IND_FUN", Decimal(70))],
        "1": [],
    }
