"""Logistica art. 57, tabelle A and B (testo unico 25 September 2025, p. 75).

Tabella A, "Percentuali per calcolo minimo contrattuale apprendisti": levels
1-6, 3° Super, 4° and 4° Junior, drivers G1 and H1 "75% 85% 100%"; "Personale
viaggiante classificato al parametro I, L 100% 100% 100%"; 6° Junior 75% and
85%, then a year at the 6° livello (the promotion of art. 6, tested apart).
Tabella B: drivers A3, B3, C3, D2, E2, F2 "90% 95% 100%".
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.catalog.loaders import load_ccnl

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"


def _years(ccnl: str, name: str) -> tuple[list[str], list[str]]:
    (track,) = [t for t in load_ccnl(ccnl).apprenticeship if t.name == name]
    assert isinstance(track, ApprenticeshipPercentage)
    shares = [str(p.percentage.normalize()) for p in track.periods]
    starts = [str(p.months_from) for p in track.periods]
    return starts, shares


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_general_table() -> None:
    """Levels 1 to 6 and the juniors: 75%, 85%, 100% by year."""
    (track,) = [t for t in load_ccnl(_STAFF).apprenticeship if t.name == "standard"]
    assert set(track.destination_levels) == {
        "1",
        "2",
        "3",
        "3S",
        "4",
        "4J",
        "5",
        "6",
        "6J",
    }
    assert _years(_STAFF, "standard") == (["0", "12", "24"], ["0.75", "0.85", "1"])


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("drivers_g_h", (["0", "12", "24"], ["0.75", "0.85", "1"])),
        ("riders", (["0"], ["1"])),
        ("drivers_a_f", (["0", "12", "24"], ["0.9", "0.95", "1"])),
    ],
    ids=["drivers-g-h", "riders", "drivers-a-f"],
)
def test_the_travelling_staff_tables(
    name: str, expected: tuple[list[str], list[str]]
) -> None:
    """G1 and H1 as the general table, I and L at 100%, A3-F2 as tabella B."""
    assert _years(_TRAVEL, name) == expected


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_percentages_are_shares() -> None:
    """Every share of the two bundles is within (0, 1]."""
    for ccnl in (_STAFF, _TRAVEL):
        for track in load_ccnl(ccnl).apprenticeship:
            if isinstance(track, ApprenticeshipPercentage):
                assert all(0 < p.percentage <= Decimal(1) for p in track.periods)
