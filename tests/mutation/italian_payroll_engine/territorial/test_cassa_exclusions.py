"""The lines a provincial Cassa Edile leaves out of its own 15% list.

Brescia excludes the fondo mutualizzazione Prevedi 0.05%; the Torino 15%
prospetto omits the fondo territoriale per la qualificazione del settore
0.20%; the Vicenza list, closed by its coefficient 0,56775%, omits the CPT
0.5% and the RLST 0.055%.  Each takes inps_base_share 0 and no solidarity;
the lines the lists name keep the CCNL share (``None``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.territorial.loaders import load_territorial_tables

if TYPE_CHECKING:
    from italian_payroll_engine.territorial.models import TerritorialElement

_EXCLUDED = {
    "IT-BS": ("fondo_mutualizzazione_prevedi",),
    "IT-TO": ("fondo_qualificazione_settore",),
    "IT-VI": ("cpt", "rlst"),
}
_KEPT = {
    "IT-BS": ("vestiario", "ape", "cpt"),
    "IT-TO": ("fondo_prepensionamenti", "ape"),
    "IT-VI": ("vestiario", "scuola_edile", "fondo_qualificazione_settore"),
    "IT-AL": ("fondo_mutualizzazione_prevedi",),
    "IT-NA": ("fondo_mutualizzazione_prevedi",),
    "IT-GE": ("vestiario", "fondo_mutualizzazione_prevedi"),
}


def _elements(province: str) -> dict[str, TerritorialElement]:
    (table,) = [
        t
        for t in load_territorial_tables("edilizia-industria")
        if province in t.provinces
    ]
    return {e.code: e for e in table.elements}


@pytest.mark.parametrize("province", sorted(_EXCLUDED))
def test_the_excluded_lines_take_no_share(province: str) -> None:
    """Share 0, kept apart from unstated, and no 10% solidarity."""
    elements = _elements(province)
    for code in _EXCLUDED[province]:
        assert elements[code].inps_base_share == 0
        assert elements[code].inps_base_share is not None
        assert elements[code].solidarity_rate == 0


@pytest.mark.parametrize("province", sorted(_KEPT))
def test_the_listed_lines_keep_the_ccnl_share(province: str) -> None:
    """A line the Cassa counts, or a table without a list, takes the CCNL 15%."""
    elements = _elements(province)
    for code in _KEPT[province]:
        assert elements[code].inps_base_share is None
