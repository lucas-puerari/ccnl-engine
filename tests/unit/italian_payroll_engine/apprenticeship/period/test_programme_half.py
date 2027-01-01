"""Hand oracle: an apprenticeship paid by the half of its stated length.

Ortofrutticoli art. 42: the apprentice of level 5 is paid "al sesto livello
per la prima metà del periodo e al sesto super per la seconda metà", for
any length from 6 months to 3 years.  A 20-month apprenticeship: month 9
is in the first half (two levels below), month 10 in the second (one below).
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.apprenticeship.period.rules import period_index
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import MissingRequiredFactError

_CCNL = load_ccnl("ortofrutticoli-agrumari")
_TRACK = _CCNL.apprenticeship_track_named("professionalizzante_meta")


@pytest.mark.parametrize(
    ("length", "elapsed", "below"),
    [(20, 9, 2), (20, 10, 1), (36, 17, 2), (36, 18, 1), (7, 3, 2), (7, 4, 1)],
)
def test_the_half_of_the_stated_length_sets_the_level(
    length: int, elapsed: int, below: int
) -> None:
    """Two levels below in the first half, one below in the second."""
    apprentice = Apprentice(months_elapsed=elapsed, programme_months=length)
    period = _TRACK.periods[period_index(_CCNL, _TRACK, apprentice)]
    assert isinstance(period, UnderClassificationPeriod)
    assert period.levels_below == below


def test_the_length_must_be_stated() -> None:
    """Without the length the half is unknown: the run stops."""
    with pytest.raises(MissingRequiredFactError, match="programme_months"):
        period_index(_CCNL, _TRACK, Apprentice(months_elapsed=3))


def test_a_track_by_halves_has_both_halves() -> None:
    """Half 1 then half 2, no other period."""
    data = _TRACK.model_dump()
    data["periods"] = data["periods"][:1]
    with pytest.raises(ValueError, match="half 1 and half 2"):
        type(_TRACK).model_validate(data)
