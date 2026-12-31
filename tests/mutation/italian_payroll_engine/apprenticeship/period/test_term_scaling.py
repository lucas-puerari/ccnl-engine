"""Hand oracle: a shorter contractual term moves the halves of the track.

Multiservizi Allegato 8: destination V is paid at III in the first half of
its 36 months and at IV in the second; a relevant diploma takes 6 months
off, so a 30-month term pays IV from month 15 (15 x 36 // 30 = 18) and V
from month 30 (30 x 36 // 30 = 36).
"""

import pytest

from italian_payroll_engine.apprenticeship.period.rules import period_index
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice

_CCNL = load_ccnl("multiservizi-anip")


def _below(destination: str, apprentice: Apprentice) -> int:
    """Return the period of the track.

    Returns:
        0 in the first half, 1 in the second, 2 once completed.
    """
    (track,) = _CCNL.apprenticeship_tracks_for(destination)
    return period_index(_CCNL, track, apprentice)


@pytest.mark.parametrize(
    ("elapsed", "programme", "below"),
    [
        (14, 30, 0),
        (15, 30, 1),
        (29, 30, 1),
        (30, 30, 2),
        (11, 24, 0),
        (12, 24, 1),
        (17, None, 0),
        (18, None, 1),
        (35, None, 1),
        (36, None, 2),
        (17, 36, 0),
        (18, 36, 1),
    ],
)
def test_stated_term_scales_destination_five(
    elapsed: int, programme: int | None, below: int
) -> None:
    """First half, then second half from the middle, then the destination."""
    apprentice = Apprentice(months_elapsed=elapsed, programme_months=programme)
    assert _below("5", apprentice) == below


def test_tracks_state_the_printed_terms() -> None:
    """Terms 24, 30, 30, 36, 36, 36 for destinations II to VII."""
    terms = {
        destination: getattr(
            _CCNL.apprenticeship_tracks_for(destination)[0], "term_months", None
        )
        for destination in ("2", "3", "4", "5", "6", "7")
    }
    assert terms == {"2": 24, "3": 30, "4": 30, "5": 36, "6": 36, "7": 36}


def test_a_track_without_a_term_ignores_the_programme() -> None:
    """Without term_months the months elapsed are read as they are."""
    (track,) = _CCNL.apprenticeship_tracks_for("5")
    plain = track.model_copy(update={"term_months": None})
    apprentice = Apprentice(months_elapsed=15, programme_months=30)
    assert period_index(_CCNL, plain, apprentice) == 0


@pytest.mark.parametrize(
    ("elapsed", "programme", "period"),
    [
        (0, 20, 0),
        (12, 20, 0),
        (13, 20, 1),
        (15, 25, 0),
        (16, 25, 1),
        (19, 30, 0),
        (20, 30, 1),
        (19, 20, 1),
        (23, 36, 0),
        (24, 36, 1),
        (3, 6, 0),
        (4, 6, 1),
        (23, None, 0),
        (24, None, 1),
    ],
)
def test_the_month_two_thirds_fall_in_is_of_the_second_period(
    elapsed: int, programme: int | None, period: int
) -> None:
    """Chimica, level H: 24 of 36; 13.33 of 20 is the 14th month, 16.67 of 25 the 17th.

    With 6 months two thirds are 4: the fifth month opens the second period.
    """
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    (track,) = (
        t for t in ccnl.apprenticeship if t.name == "professionalizzante_lubrificanti_h"
    )
    apprentice = Apprentice(months_elapsed=elapsed, programme_months=programme)

    assert period_index(ccnl, track, apprentice) == period
