"""Pubblici esercizi FIPE art. 200, the top-up of the maternity leave (2018 text).

"per un periodo di cinque mesi, ad un'integrazione dell'indennità a carico
dell'INPS, da corrispondersi dal datore di lavoro, a proprio carico, in
modo da raggiungere complessivamente la misura del cento per cento della
retribuzione giornaliera netta": 100% of the net daily pay for the five
months of the compulsory leave, 150 days.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("pubblici-esercizi-fipe-angem").work_rules


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_top_up_of_art_200() -> None:
    """To 100% of the net daily pay for 150 days."""
    assert _WORK is not None
    assert _WORK.insured_absence is not None
    maternity = _WORK.insured_absence.maternity
    assert maternity is not None

    assert (
        maternity.integration_rate,
        maternity.net_basis,
        maternity.integration_days,
    ) == (Decimal(1), True, 150)
