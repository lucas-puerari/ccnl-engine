"""The indennità di funzione of the quadri of the agenti immobiliari, by role.

CCNL agenti immobiliari FIAIP of 19 May 2025, Art. 162 note (*) (p. 97,
sha256 560d16410d3e41dc0bfb00bfe2a40ef65f2cd900234aeaee92018ed9fa21ead5):
"Ai quadri dipendenti da imprese di mediazione, nei casi di responsabilità
di unità operative o di unità locali, è riconosciuta una indennità di
funzione di € 250,00 mensili per 12 mensilità": paid on the monthly runs,
not on the extra months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_quadri_of_the_consorzi_di_bonifica_take_140() -> None:
    """Consorzi di bonifica, Art. 78 (FLAI-CGIL text, p. 83, sha256 558ceea9...).

    "un'indennità di funzione in misura fissa pari ad Euro 140,00, da
    corrispondere per quattordici mensilità" to every quadro: the Area
    Quadri levels AQ162, AQ164, AQ185 and AQ187 (p. 11), no other level.
    """
    ccnl = load_ccnl("consorzi-di-bonifica-snebi")
    day = date(2026, 3, 1)
    paid = {
        level.code: [
            a.monthly.value_at(day)
            for a in level.fixed_allowances
            if a.code == "IND_FUNZIONE_QUADRI"
        ]
        for level in ccnl.levels
    }
    assert {code for code, amounts in paid.items() if amounts} == {
        "AQ162",
        "AQ164",
        "AQ185",
        "AQ187",
    }
    assert all(amounts == [Decimal("140.00")] for amounts in paid.values() if amounts)
