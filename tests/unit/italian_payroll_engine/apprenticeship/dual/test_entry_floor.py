"""Formazione professionale Allegato 13 b: the third-level entry floor.

CCNL 2024-2027 (PDF p. 181, sha256
9b42f827613b72c414f475c30a8aaf0ff107baafc954b5c178feffb12a3990cf): "la
percentuale retributiva di ingresso non può essere inferiore a quella
percepita al termine dell'apprendistato professionalizzante".  The first
year pays 70%; after a professionalising apprenticeship ended at 85% the
apprentice keeps 85%, one that ended at 60% takes the 70%.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Apprentice

if TYPE_CHECKING:
    from italian_payroll_engine.apprenticeship.dual.models import DualTrack


def _track(name: str) -> DualTrack:
    ccnl = load_ccnl("formazione-professionale")
    return next(t for t in ccnl.dual_apprenticeship if t.name == name)


@pytest.mark.census("formazione-professionale")
@pytest.mark.parametrize(
    ("prior", "rate"),
    [
        (Decimal("0.85"), Decimal("0.85")),
        (Decimal("0.60"), Decimal("0.70")),
        (None, Decimal("0.70")),
    ],
)
def test_the_entry_rate_is_at_least_the_last_professionalising_one(
    prior: Decimal | None, rate: Decimal
) -> None:
    """The higher of the first-year 70% and the stated earlier rate."""
    track = _track("alta_formazione_ricerca")
    first = track.periods[0]
    assert track.floored(first, prior).work_rate == rate


def test_a_track_without_the_floor_keeps_its_rate() -> None:
    """The first-level track has no entry floor: 50% whatever came before."""
    track = _track("primo_livello")
    first = track.periods[0]
    assert track.floored(first, Decimal("0.85")) is first


def test_the_prior_rate_is_a_share() -> None:
    """A rate above 1 is rejected."""
    with pytest.raises(InvalidInputError, match="prior_rate"):
        Apprentice(months_elapsed=0, prior_rate=Decimal("1.5"))
