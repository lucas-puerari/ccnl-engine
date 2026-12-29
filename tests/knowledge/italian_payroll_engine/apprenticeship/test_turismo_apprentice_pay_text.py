"""Turismo apprenticeship pay, art. 9 of the agreement of 17 April 2012.

PDF p. 6: "La retribuzione degli apprendisti è determinata con riferimento
alla normale retribuzione dei lavoratori qualificati di pari livello,
secondo le seguenti proporzioni: - primo anno 80% - secondo anno 85% -
terzo anno 90% - dal quarto anno 95%".  The fourth year exists only on the
longer tracks (42 and 48 months, Annex 4); ``maximum_months`` is the
contractual maximum, not a termination date, so month 36 reads 95%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice


def _rate(months: int) -> Decimal | None:
    ccnl = load_ccnl("turismo-federalberghi")
    _, rate, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("4"),
        Apprentice(months_elapsed=months),
        0,
        frozenset(),
        date(2026, 3, 1),
    )
    return rate


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("months", "rate"),
    [(0, "0.80"), (11, "0.80"), (12, "0.85"), (24, "0.90"), (35, "0.90"), (36, "0.95")],
)
def test_the_yearly_rates_of_art_9(months: int, rate: str) -> None:
    """80, 85, 90% in the first three years, 95% from the fourth."""
    assert _rate(months) == Decimal(rate)
