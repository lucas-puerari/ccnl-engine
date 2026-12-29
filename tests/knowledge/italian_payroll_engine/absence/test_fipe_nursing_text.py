"""FIPE art. 202 (CCNL 8 February 2018, PDF p. 141): the daily rests.

"Per detti riposi, è dovuta dall'INPS un'indennità pari all'intero
ammontare della retribuzione relativa ai riposi medesimi. (4) L'indennità è
anticipata dal datore di lavoro".  Level 4, ten hours in March 2026: 10 x
1,652.69 / 172 (art. 160) = 96.09 off the pay and 96.09 advanced for INPS,
no employer integration.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.absence.parental_cases import (
    NURSING,
    decision,
)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_daily_rests_of_art_202() -> None:
    """Ten hours of rest: off the pay and paid back in full by INPS."""
    assert decision("pubblici-esercizi-fipe-angem", NURSING) == (
        Decimal("96.09"),
        Decimal("96.09"),
        Decimal(0),
    )
