"""Laterizi, renewal of 31 October 2025 (ipotesi, p. 9): the minimi by tranche.

"i minimi contrattuali sono incrementati a partire dalle date sotto indicate
dei seguenti importi mensili", by parameter, on 1.10.2025, 1.7.2026,
1.7.2027 and 1.7.2028: 220 (AS, ASQ) 145,59 88,97 88,97 8,09; 185 (A)
122,43 74,82 74,82 6,80; ... 100 (F) 66,18 40,44 40,44 3,68.  Each minimo is
the previous one plus the increase: AS 2257.03 + 145.59 = 2402.62, then
2491.59, 2580.56 and 2588.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("laterizi-industria-f021")

_TRANCHES = (date(2025, 10, 1), date(2026, 7, 1), date(2027, 7, 1), date(2028, 7, 1))
_INCREASES = {
    "AS": ("145.59", "88.97", "88.97", "8.09"),
    "ASQ": ("145.59", "88.97", "88.97", "8.09"),
    "A": ("122.43", "74.82", "74.82", "6.80"),
    "B": ("99.93", "61.07", "61.07", "5.55"),
    "CS": ("94.63", "57.83", "57.83", "5.26"),
    "C": ("90.00", "55.00", "55.00", "5.00"),
    "D": ("83.38", "50.96", "50.96", "4.63"),
    "E": ("77.43", "47.32", "47.32", "4.30"),
    "F": ("66.18", "40.44", "40.44", "3.68"),
}


@pytest.mark.parametrize("level", list(_INCREASES), ids=list(_INCREASES))
def test_each_tranche_adds_its_increase(level: str) -> None:
    """Every tranche is the minimo before it plus the signed increase."""
    (found,) = [
        lv for lv in load_ccnl("laterizi-industria-f021").levels if lv.code == level
    ]
    before = found.base_salary.value_at(date(2025, 9, 30))
    for day, increase in zip(_TRANCHES, _INCREASES[level], strict=True):
        now = found.base_salary.value_at(day)
        assert now - before == Decimal(increase), day
        before = now


def test_the_as_minimo() -> None:
    """AS: 2402.62, 2491.59, 2580.56, 2588.65."""
    (found,) = [
        lv for lv in load_ccnl("laterizi-industria-f021").levels if lv.code == "AS"
    ]
    assert [str(found.base_salary.value_at(day)) for day in _TRANCHES] == [
        "2402.62",
        "2491.59",
        "2580.56",
        "2588.65",
    ]
