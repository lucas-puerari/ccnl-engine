"""CED, ICT, Professioni Digitali e STP, accordo del 28 luglio 2025, pp. 28-29.

Art. 172, Tabella A, "paga base contrattuale lorda" at 1/9/2025, 1/6/2026,
1/3/2027 and 1/1/2028 for every level; the quadri function allowance "per
quattordici mensilità" from 1/9/2025, 1/9/2026 and 1/9/2027.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("ced-assoced")

_TRANCHES = (date(2025, 9, 1), date(2026, 6, 1), date(2027, 3, 1), date(2028, 1, 1))
_TABLE_A = {
    "QDIR": ("2969.23", "3041.65", "3114.07", "3186.49"),
    "Q": ("2698.46", "2764.28", "2830.09", "2895.91"),
    "1": ("2316.80", "2373.31", "2429.81", "2486.32"),
    "2": ("2074.17", "2124.76", "2175.35", "2225.94"),
    "3S": ("1988.66", "2037.17", "2085.67", "2134.17"),
    "3": ("1861.71", "1907.12", "1952.52", "1997.93"),
    "4": ("1732.26", "1774.51", "1816.76", "1859.01"),
    "5": ("1649.30", "1689.53", "1729.75", "1769.98"),
    "6": ("1392.83", "1426.80", "1460.77", "1494.74"),
}
_FUNCTION = {
    "QDIR": ("287.00", "296.00", "306.00"),
    "Q": ("250.00", "258.00", "266.00"),
}


@pytest.mark.parametrize("level", list(_TABLE_A), ids=list(_TABLE_A))
def test_table_a_every_tranche(level: str) -> None:
    """The four columns of Tabella A, on their first day and the day before."""
    (found,) = [lv for lv in load_ccnl("ced-assoced").levels if lv.code == level]
    for day, value in zip(_TRANCHES, _TABLE_A[level], strict=True):
        assert found.base_salary.value_at(day) == Decimal(value)
    for day, before in zip(_TRANCHES[1:], _TABLE_A[level], strict=False):
        assert found.base_salary.value_at(day - timedelta(days=1)) == Decimal(before)


@pytest.mark.parametrize("level", list(_FUNCTION), ids=list(_FUNCTION))
def test_quadri_function_allowance(level: str) -> None:
    """287/296/306 and 250/258/266 from each 1 September."""
    (found,) = [lv for lv in load_ccnl("ced-assoced").levels if lv.code == level]
    (allowance,) = [a for a in found.fixed_allowances if a.code == "INDENNITA_FUNZIONE"]
    days = (date(2025, 9, 1), date(2026, 9, 1), date(2027, 9, 1))
    assert [allowance.monthly.value_at(d) for d in days] == [
        Decimal(v) for v in _FUNCTION[level]
    ]
    assert allowance.monthly.value_at(date(2026, 8, 31)) == Decimal(_FUNCTION[level][0])
