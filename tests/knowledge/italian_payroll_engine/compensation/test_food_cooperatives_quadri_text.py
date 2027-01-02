"""Cooperazione alimentare, art. 23: the function allowance of the quadri.

"la misura minima della indennità di funzione è di €. 120,00 (centoventi)
per i quadri di livello 1A e di €. 90,00 (novanta) per i quadri di primo
livello", and the level alone does not make a quadro.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("alimentaristi-cooperative-e016")


@pytest.mark.parametrize(
    ("level", "amount"), [("1A", "120.00"), ("1", "90.00")], ids=["1A", "1"]
)
def test_the_allowance_of_a_quadro(level: str, amount: str) -> None:
    """The gross pay of a quadro is that of the level plus the allowance."""
    plain, quadro = (
        run(
            "regular",
            3,
            ccnl="alimentaristi-cooperative-e016",
            employment={"level_code": level, "roles": roles},
        )
        for roles in (frozenset[str](), frozenset({"quadro"}))
    )
    assert quadro.period_gross - plain.period_gross == Decimal(amount)
