"""Turismo arts. 181 and 178 c. 2 lett. c: daily rests and paternity.

Art. 181 c. 3 (2010 text, PDF p. 154): "è dovuta dall'INPS un'indennità pari
all'intero ammontare della retribuzione relativa ai riposi medesimi",
advanced by the employer (c. 4).  Level 4, ten hours in March 2026: 10 x
1,660.69 / 172 = 96.55 off the pay and advanced, no integration.

Art. 178 c. 2 lett. c (renewal of 5 July 2024, PDF p. 53): "dieci giorni
lavorativi [...] un'indennità giornaliera pari al 100% della retribuzione,
posta a carico dell'INPS ed anticipata dal datore di lavoro".  Ten working
days from 2 March 2026: 10 x 1,660.69 / 26 = 638.73 off the pay, 10 x
1,660.69 x 14 / 12 / 30 = 645.82 of indemnity (the 13th and 14th in the
daily pay of INPS), no integration.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.events import PaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.absence.parental_cases import (
    NURSING,
    TEN_DAYS,
    decision,
)


@pytest.mark.census("turismo-federalberghi")
def test_the_daily_rests_of_art_181() -> None:
    """Ten hours of rest: off the pay and paid back in full by INPS."""
    assert decision("turismo-federalberghi", NURSING) == (
        Decimal("96.55"),
        Decimal("96.55"),
        Decimal(0),
    )


@pytest.mark.census("turismo-federalberghi")
def test_the_ten_days_of_paternity_of_art_178() -> None:
    """No employer day; the INPS indemnity advanced in the pay."""
    assert len(TEN_DAYS) == 10
    assert decision("turismo-federalberghi", PaternityLeaveEvent(TEN_DAYS)) == (
        Decimal("638.73"),
        Decimal("645.82"),
        Decimal(0),
    )
