"""The tables of the element for the firms without second-level bargaining.

Industry, art. 51 bis (text of 2024, PDF p. 119): the columns 'fino al
31/12/2026' and 'dal 1/01/2027'.  Cooperatives, art. 5 C (signed agreement
of 14 May 2024, PDF pp. 3-4): 'a partire dal 1° gennaio 2023' and 'A partire
dal 1 gennaio 2027'.  The two print the same amounts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance

_CODES = ("1S", "1", "2", "3A", "3", "4", "5", "6")
_UNTIL_2026 = "50.37 43.80 36.14 31.76 28.47 26.28 24.09 21.90"
_FROM_2027 = "75.55 65.69 54.20 47.63 42.70 39.42 36.13 32.85"
_BOTH = ["alimentari-federalimentare", "alimentaristi-cooperative-e016"]


def _elements(ccnl: str) -> dict[str, Allowance]:
    """Return the element of each level, 1A named 1S as in the clause.

    Returns:
        The allowance by level code of the table.
    """
    return {
        "1S" if level.code == "1A" else level.code: allowance
        for level in load_ccnl(ccnl).levels
        if not level.subsectors
        for allowance in level.fixed_allowances
        if allowance.code == "MANCATA_CONTRATTAZIONE"
    }


@pytest.mark.parametrize(
    ("days", "row"),
    [
        ((date(2023, 12, 1), date(2026, 12, 31)), _UNTIL_2026),
        ((date(2027, 1, 1), date(2028, 6, 1)), _FROM_2027),
    ],
    ids=["2026", "2027"],
)
@pytest.mark.parametrize("ccnl", _BOTH)
def test_the_eight_amounts(ccnl: str, days: tuple[date, date], row: str) -> None:
    """Every level, on the first and on a last day of each column."""
    table = dict(zip(_CODES, map(Decimal, row.split()), strict=True))

    for day in days:
        got = {c: a.monthly.value_at(day) for c, a in _elements(ccnl).items()}
        assert got == table


@pytest.mark.parametrize("ccnl", _BOTH)
def test_the_element_counts_for_no_other_institute(ccnl: str) -> None:
    """'non hanno riflesso alcuno sugli istituti contrattuali e/o di legge'."""
    for element in _elements(ccnl).values():
        assert element.months_per_year == 12
        assert not element.tfr_relevant
        assert not element.absence_relevant
        assert not element.indemnity_relevant
        assert element.replaced_by == "second_level_premium"
