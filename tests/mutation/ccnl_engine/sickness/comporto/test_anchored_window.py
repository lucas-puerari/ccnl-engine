"""ANAS art. 48 c. 2: 24 months within an arc of 48 from the first episode.

The arc opens on the first day of the first episode (1 March 2022) and
holds to 28 February 2026; an episode of 1 June 2026 opens the next arc.
"""

from datetime import date

import pytest

from ccnl_engine.sickness.comporto.models import ComportoWindow

_ANCHORED = ComportoWindow(
    seniority_months_from=0, window_months=48, comporto_days=720, anchored=True
)
_STARTS = [date(2022, 3, 1), date(2024, 5, 10), date(2026, 6, 1)]


@pytest.mark.parametrize(
    ("day", "first"),
    [
        (date(2022, 3, 5), date(2022, 3, 1)),
        (date(2024, 5, 12), date(2022, 3, 1)),
        (date(2026, 6, 3), date(2026, 6, 1)),
    ],
)
def test_the_arc_opens_on_its_first_episode(day: date, first: date) -> None:
    """Within the 48 months the first episode anchors; after them, the next."""
    assert _ANCHORED.first_day(day, _STARTS) == first


def test_without_episodes_the_window_ends_on_the_day() -> None:
    """No known episode: the window is the 48 months ending on the day."""
    assert _ANCHORED.first_day(date(2026, 6, 3)) == date(2022, 6, 4)
