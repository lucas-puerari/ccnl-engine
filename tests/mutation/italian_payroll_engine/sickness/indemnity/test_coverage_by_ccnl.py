"""A coverage rule can name the CCNLs it concerns.

INPS circ. 132/2021 par. 1: the subordinate workers insured with the Fondo
pensioni lavoratori dello spettacolo have the sickness cover, operai and
impiegati alike; the cinema CCNLs are filed under the industry, whose
impiegati INPS does not cover.
"""

from __future__ import annotations

from italian_payroll_engine.sickness.indemnity.models import SickPayCoverage

_CINEMA = SickPayCoverage(
    ccnls=frozenset({"cinema-audiovisivi-industria"}), covered=True, source="INPS"
)


def test_rule_matches_only_its_ccnl() -> None:
    """The rule of the cinema concerns that CCNL, whatever the sector."""
    assert _CINEMA.matches(
        "industria", "impiegato", "permanent", "cinema-audiovisivi-industria"
    )
    assert not _CINEMA.matches(
        "industria", "impiegato", "permanent", "commercio-confcommercio"
    )
    assert not _CINEMA.matches("industria", "impiegato", "permanent")
