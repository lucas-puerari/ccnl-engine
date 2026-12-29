"""The pay of CCNL Logistica, Trasporto e Spedizione from the testo unico.

Testo unico of the renewal of 6 December 2024 (Confetra, sha256
99d743d0924958c9cea8e80ec97377763090ad2b3b84d1a4bb8aa5900f0d6e24),
"Minimi contrattuali mensili ed EPA", personale non viaggiante, pp. 80-81,
read on 14 October 2026: the base salary of the bundle is the minimo of
each tranche and the allowance EPA its EPA, apart (art. 57 c. 8, maintainer
decision of 2026-12-19).  Three levels at each tranche change.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = load_ccnl("logistica-trasporto-confetra")
_TRANCHES = (date(2025, 1, 1), date(2026, 1, 1), date(2027, 1, 1), date(2027, 6, 1))
#: Level, (minimo, EPA) of each tranche, as printed.
_TABLE = (
    (
        "1",
        (
            ("2326.61", "36.67"),
            ("2374.79", "36.67"),
            ("2374.79", "73.34"),
            ("2386.84", "110.00"),
        ),
    ),
    (
        "4",
        (
            ("1786.59", "26.67"),
            ("1823.56", "26.67"),
            ("1823.56", "53.34"),
            ("1832.80", "80.00"),
        ),
    ),
    (
        "6",
        (
            ("1592.38", "23.33"),
            ("1625.41", "23.33"),
            ("1625.41", "46.66"),
            ("1633.67", "70.00"),
        ),
    ),
)


@pytest.mark.parametrize(("level", "rows"), _TABLE)
def test_base_salary_is_the_minimo_and_the_epa_an_allowance(
    level: str, rows: tuple[tuple[str, str], ...]
) -> None:
    """Minimo and EPA of each tranche, the tranche before the day before."""
    found = _CCNL.level_by_code(level)
    epa = next(a for a in found.fixed_allowances if a.code == "EPA")
    pairs = [(Decimal(m), Decimal(e)) for m, e in rows]

    def at(day: date) -> tuple[Decimal, Decimal]:
        return found.base_salary.value_at(day), epa.monthly.value_at(day)

    for start, pair in zip(_TRANCHES, pairs, strict=True):
        assert at(start) == pair
    for start, previous in zip(_TRANCHES[1:], pairs, strict=False):
        assert at(start - timedelta(days=1)) == previous
    assert not epa.apprenticeship_pct_relevant
