"""Turismo art. 152 c. 2, ipotesi of 5 July 2024, PDF p. 43 (sha256 a84052fc9e30).

"per gli alberghi a una e due stelle e dei campeggi con un numero di
presenze - licenza non superiore a milleduecento, i valori di paga base
nazionale conglobata mensile sono i seguenti", from July 2024 to November
2027.  "Le riduzioni di cui al presente comma non si applicano alle
qualifiche di cuoco, cameriere e barista inquadrate al quinto livello,
nonché ai dipendenti degli ostelli ed ai dipendenti dei bed and breakfast e
degli affittacamere": those workers take the general table of
turismo-federalberghi.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_LEVELS = ("A", "B", "1", "2", "3", "4", "5", "6s", "6", "7")
_TABLE = {
    date(2024, 7, 1): (
        "2298.57 2128.24 1982.17 1812.35 1709.80 "
        "1613.98 1513.73 1455.81 1435.10 1344.96"
    ),
    date(2025, 6, 1): (
        "2355.58 2181.02 2031.35 1857.29 1752.19 "
        "1653.98 1551.24 1491.89 1470.66 1378.29"
    ),
    date(2026, 5, 1): (
        "2405.46 2227.20 2074.38 1896.62 1789.29 "
        "1688.98 1584.07 1523.45 1501.77 1407.44"
    ),
    date(2027, 4, 1): (
        "2455.35 2273.39 2117.40 1935.95 1826.38 "
        "1723.98 1616.89 1555.01 1532.89 1436.60"
    ),
    date(2027, 11, 1): (
        "2483.86 2299.78 2141.99 1958.42 1847.57 "
        "1743.98 1635.65 1573.04 1550.67 1453.26"
    ),
}


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize("on", list(_TABLE), ids=[d.isoformat() for d in _TABLE])
def test_the_small_hotels_table(on: date) -> None:
    """Each column of the art. 152 c. 2 table, level by level."""
    ccnl = load_ccnl("turismo-federalberghi-alberghi-minori")
    expected = dict(zip(_LEVELS, (Decimal(v) for v in _TABLE[on].split()), strict=True))

    assert {
        level.code: level.base_salary.value_at(on) for level in ccnl.levels
    } == expected
