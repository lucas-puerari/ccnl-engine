"""Commercio, agenzie di scommesse: protocol 2, art. 5 (2026 text, PDF pp. 512-513).

"Il personale di cui al presente accordo ha diritto ad un periodo di ferie
annuali nella misura di ventisei giorni lavorativi" and "Nelle ipotesi di
risoluzione del rapporto di lavoro, l'indennità sostitutiva delle ferie si
calcola dividendo per ventisei la retribuzione mensile": the 26 days and
the divisor 26 of art. 162 of the CCNL, which an employer of the
sub-sector keeps.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.working_time.subsector.rules import with_subsector


@pytest.mark.census("commercio-confcommercio")
def test_a_betting_agency_pays_the_ferie_left_at_one_twenty_sixth() -> None:
    """26 working days of ferie, the indemnity at the monthly pay over 26."""
    ccnl, unknown = with_subsector(
        load_ccnl("commercio-confcommercio"), "agenzie_scommesse", None, level_code="5"
    )
    work = ccnl.work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.termination is not None

    assert not unknown
    assert rules.default_annual_days == Decimal(26)
    assert rules.termination.ferie_divisor == Decimal(26)
