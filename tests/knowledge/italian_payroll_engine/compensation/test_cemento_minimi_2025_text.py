"""Cemento art. 44 (CCNL 8 May 2025, PDF pp. 133-135, printed 117-119).

Every cell of the "Minimi tabellari contrattuali mensili" (p. 134) at the
four dates, and each tranche as the minimo before it plus the "Aumenti
retributivi mensili" of p. 133.  The increases table dates the second and
third tranches 01/12/2026 and 01/12/2027, the minimi table 01/10/2026 and
01/10/2027: the bundle takes October, the reading the press of the renewal
gives (60, 60 and 55 euro at parameter 140 from 1 October 2025, 2026 and
2027) and the one more favourable to the worker.

The area esecutiva also takes "euro 7,75 lordi mensili, corrisposto quale
superminimo collettivo di gruppo da valere agli effetti di tutti gli
istituti contrattuali come paga base" (p. 135): the bundle adds it to AE1.
"""

from __future__ import annotations

import itertools
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("cemento-calce-gesso-industria")

_DATES = (date(2024, 12, 31), date(2025, 10, 1), date(2026, 10, 1), date(2027, 10, 1))

#: p. 134, minimi at 31/12/2024 and from the three tranches.
_MINIMI = {
    "AD3": ("2447.73", "2537.73", "2627.73", "2710.23"),
    "AD2": ("2191.28", "2271.85", "2352.42", "2426.28"),
    "AD1": ("2004.78", "2078.49", "2152.20", "2219.77"),
    "AC3": ("1899.91", "1969.77", "2039.63", "2103.67"),
    "AC2": ("1830.00", "1897.29", "1964.58", "2026.26"),
    "AC1": ("1736.73", "1800.59", "1864.45", "1922.99"),
    "AS3": ("1631.82", "1691.82", "1751.82", "1806.82"),
    "AS2": ("1561.91", "1619.34", "1676.77", "1729.41"),
    "AS1": ("1503.63", "1558.92", "1614.21", "1664.89"),
    "AQ2": ("1410.36", "1462.22", "1514.08", "1561.62"),
    "AQ1": ("1352.05", "1401.76", "1451.47", "1497.04"),
    "AE1": ("1167.14", "1210.00", "1252.86", "1292.15"),
}

#: p. 133, the three increases of each level.
_AUMENTI = {
    "AD3": ("90.00", "90.00", "82.50"),
    "AD2": ("80.57", "80.57", "73.86"),
    "AD1": ("73.71", "73.71", "67.57"),
    "AC3": ("69.86", "69.86", "64.04"),
    "AC2": ("67.29", "67.29", "61.68"),
    "AC1": ("63.86", "63.86", "58.54"),
    "AS3": ("60.00", "60.00", "55.00"),
    "AS2": ("57.43", "57.43", "52.64"),
    "AS1": ("55.29", "55.29", "50.68"),
    "AQ2": ("51.86", "51.86", "47.54"),
    "AQ1": ("49.71", "49.71", "45.57"),
    "AE1": ("42.86", "42.86", "39.29"),
}

_SUPERMINIMO_AE = {"AE1": Decimal("7.75")}


def _bundle() -> dict[str, tuple[Decimal, ...]]:
    levels = load_ccnl("cemento-calce-gesso-industria").levels
    return {
        lv.code: tuple(lv.base_salary.value_at(day) for day in _DATES) for lv in levels
    }


def test_every_cell_of_the_minimi_table() -> None:
    """12 levels at 4 dates; AE1 with the superminimo of 7.75."""
    expected = {
        code: tuple(Decimal(v) + _SUPERMINIMO_AE.get(code, Decimal(0)) for v in row)
        for code, row in _MINIMI.items()
    }

    assert _bundle() == expected


def test_each_tranche_adds_the_signed_increase() -> None:
    """The minimi of p. 134 are those of 31/12/2024 plus the p. 133 increases."""
    for code, row in _MINIMI.items():
        values = [Decimal(v) for v in row]
        steps = [b - a for a, b in itertools.pairwise(values)]
        assert steps == [Decimal(a) for a in _AUMENTI[code]], code


@pytest.mark.parametrize(
    ("day", "tranche"),
    [
        (date(2026, 9, 30), 1),
        (date(2026, 10, 1), 2),
        (date(2026, 11, 30), 2),
        (date(2027, 10, 1), 3),
    ],
    ids=["september-2026", "october-2026", "november-2026", "october-2027"],
)
def test_the_tranches_start_in_october(day: date, tranche: int) -> None:
    """October 2026 and 2027, not December: AS3 at the tranche of the day."""
    (as3,) = (
        lv
        for lv in load_ccnl("cemento-calce-gesso-industria").levels
        if lv.code == "AS3"
    )

    assert as3.base_salary.value_at(day) == Decimal(_MINIMI["AS3"][tranche])
