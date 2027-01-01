"""The Vetro tables B, B-bis, C and D, levels of their sub-sector.

Signed tables of 9 April 2026 (FILCTEM, pp. 3-4), "Minimi al 01/01/2026":
Tabella "C" "1 100 1.166,10**", "* Più € 10,33 a titolo di EDR", "** Più
€ 5,28 di superminimo"; Tabella "D" "L 100 1.125,88", "A 214,9 2.389,31".
Tables of 2023-2025 (p. 5): Tabella "B" "1 100 [...] 1.093,72** [...]
1.128,79**" from 01/01/2024 and 01/04/2025, Tabella "B-bis" the same
amounts from 01/04/2024 and 01/07/2025.  Tabella "A" stays the table of a
run that states no sub-sector: "F 1 100 1.683,88".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_VETRO = "vetro-meccanizzato-assovetro"


@pytest.mark.parametrize(
    ("subsector", "month", "base"),
    [
        ("trasformazione", 5, "1128.79"),
        ("trasformazione_vetro_piano", 5, "1093.72"),
        ("trasformazione_vetro_piano", 7, "1128.79"),
    ],
)
def test_the_b_bis_tranches(subsector: str, month: int, base: str) -> None:
    """2025: Tabella B-bis reaches the amounts of Tabella B three months later."""
    ccnl, _ = with_subsector(load_ccnl(_VETRO), subsector, None)
    level = ccnl.level_by_code("TR_1")
    assert level.base_salary.value_at(date(2025, month, 1)) == Decimal(base)
