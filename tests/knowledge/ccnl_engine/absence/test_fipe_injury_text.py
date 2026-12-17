"""Pubblici esercizi FIPE arts. 191 and 193, the work injury (2018 text).

Art. 191 c. 3: "l'intera retribuzione per la giornata in cui avviene
l'infortunio ed una indennità pari al sessanta per cento della normale
retribuzione giornaliera per i tre giorni successivi (periodo di
carenza)"; c. 4: "una integrazione dell'indennità corrisposta dall'INAIL
fino a raggiungere il cento per cento della retribuzione".  Art. 193: the
INAIL indemnity advanced to the workers with an open-ended contract.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("pubblici-esercizi-fipe-angem").work_rules


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_injury_of_arts_191_and_193() -> None:
    """60% for the carenza, the INAIL indemnity topped up to 100%."""
    assert _WORK is not None
    assert _WORK.insured_absence is not None
    injury = _WORK.insured_absence.injury
    assert injury is not None

    assert (
        injury.carenza_rate,
        injury.integration_rate,
        injury.advanced,
        injury.advanced_permanent_only,
    ) == (Decimal("0.60"), Decimal(1), True, True)
