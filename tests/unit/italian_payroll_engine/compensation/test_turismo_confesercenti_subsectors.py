"""Turismo Confesercenti: the pubblici esercizi and their aziende minori tables.

The ipotesi of 22 July 2024 (printed pp. 39-41) prints the tables of the
sezione pubblici esercizi, stabilimenti balneari, alberghi diurni and of
the aziende minori (arts. 291 and 345): level 7 is 1,390.20 and 1,387.62
EUR from June 2026, against the 1,412.60 of the alberghi from May 2026.
The same tables are those of the beaches and of the day hotels (Allegato Z2,
CNEL 246905, PDF p. 422, "PUBBLICI ESERCIZI, STABILIMENTI BALNEARI E ALBERGHI
DIURNI"); the third and fourth category beaches have the lower one (art. 363).
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("turismo-confesercenti")


@pytest.mark.parametrize(
    ("subsector", "source"),
    [
        ("stabilimenti_balneari", "pubblici_esercizi"),
        ("alberghi_diurni", "pubblici_esercizi"),
        ("stabilimenti_balneari_terza_quarta_categoria", "aziende_minori"),
    ],
)
def test_the_beaches_and_day_hotels_repeat_a_table(subsector: str, source: str) -> None:
    """Every level and date, and the seniority increments, are the same."""
    ccnl = load_ccnl("turismo-confesercenti")
    tables = [level.base_salary_by_subsector for level in ccnl.levels]
    increments = ccnl.parameters.seniority_increments_by_subsector
    assert len(tables) == 10
    assert all(table[subsector] == table[source] for table in tables)
    assert increments[subsector] == increments[source]
