"""Industria turistica: the smaller firms keep every rule of their comparto.

CCNL of 14 November 2016: arts. 178 (p. 159), 203 (p. 176), 240 (p. 202), 270
(pp. 226-227) and 341 (p. 255) lower the paga base and nothing else.  The ports
(Titolo XIII, p. 193) take the rules of the hotels.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from collections.abc import Iterator

_CCNL = "industria-turistica-federturismo"
_PARENT = {
    "agenzie_viaggio_minori": "imprese_viaggi_turismo",
    "alberghi_minori": "strutture_alberghiere",
    "aria_aperta_minori": "aria_aperta",
    "porti_turistici": "strutture_alberghiere",
    "pubblici_esercizi_terza_quarta_categoria": "pubblici_esercizi",
    "stabilimenti_balneari_terza_quarta_categoria": "stabilimenti_balneari",
}


def _scopes(value: object, path: str = "") -> Iterator[tuple[str, set[str]]]:
    """Yield every list of sub-sectors of the agreement, but the pay tables.

    Yields:
        The path and the codes, a mapping by sub-sector included.
    """
    if isinstance(value, dict):
        for key, item in value.items():
            here = f"{path}.{key}"
            if key.endswith("subsectors") and item:
                yield here, set(item)
            elif key in {"subsector_rules", "seniority_increments_by_subsector"}:
                yield here, set(item)
            if not key.endswith("by_subsector"):
                yield from _scopes(item, here)
    elif isinstance(value, list | tuple):
        for index, item in enumerate(value):
            yield from _scopes(item, f"{path}[{index}]")


def _plain(value: object) -> object:
    """Return a rule without its sources.

    Returns:
        The value with every ``provenance`` left out.
    """
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items() if k != "provenance"}
    if isinstance(value, list | tuple):
        return [_plain(item) for item in value]
    return value


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize("small", _PARENT)
def test_a_smaller_firm_is_named_with_its_comparto(small: str) -> None:
    """In every band, exclusion and rule set of the agreement."""
    scopes = dict(_scopes(load_ccnl(_CCNL).model_dump()))
    assert len(scopes) > 10
    apart = {
        p
        for p, codes in scopes.items()
        if (_PARENT[small] in codes) != (small in codes)
    }
    assert apart == set()


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    "small",
    [
        s
        for s, p in _PARENT.items()
        if p not in {"strutture_alberghiere", "aria_aperta"}
    ],
)
def test_the_rules_of_a_smaller_firm_are_those_of_its_comparto(small: str) -> None:
    """Hours, permits, sickness, injury, notice and commissions."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    rules = work.subsector_rules
    assert _plain(rules[small].model_dump()) == _plain(
        rules[_PARENT[small]].model_dump()
    )
