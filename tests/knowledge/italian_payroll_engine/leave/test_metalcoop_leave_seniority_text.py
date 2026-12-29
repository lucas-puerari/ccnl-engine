"""Metalmeccanica cooperative art. 10 (CCNL of 22 July 2025, p. 103): ferie.

"un giorno di ferie aggiuntivo per i lavoratori con più di 5 anni di
anzianità, un ulteriore giorno ... - 2 complessivi - per i lavoratori con più
di 16 anni di anzianità, tre ulteriori giorni ... - 5 complessivi - per i
lavoratori con più di 22 anni di anzianità": 20, 21, 22 and 25 days on a
five-day week.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("metalmeccanica-cooperative")


def test_the_seniority_tiers_of_art_10() -> None:
    """Four weeks, one more day after 5 years, two after 16, five after 22."""
    rules = load_ccnl("metalmeccanica-cooperative").work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    tiers = [
        (t.service_months_min, str(t.annual_days))
        for t in rules.leave_rules.entitlement_tiers
    ]
    assert tiers == [(0, "20"), (60, "21"), (192, "22"), (264, "25")]
