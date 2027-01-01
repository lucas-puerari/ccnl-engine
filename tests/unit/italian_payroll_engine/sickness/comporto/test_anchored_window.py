"""ANAS art. 48 c. 2: 24 months within an arc of 48 from the first episode.

The arc opens on the first day of the first episode (1 March 2022) and
holds to 28 February 2026; an episode of 1 June 2026 opens the next arc.
An illness that runs over the end of an arc opens the next one on the day
the arc ends on, its earlier days left in the arc before.
"""

from datetime import date

import pytest

from italian_payroll_engine.sickness.comporto.models import ComportoWindow

_ANCHORED = ComportoWindow(
    seniority_months_from=0, window_months=48, comporto_days=720, anchored=True
)
_SPANS = [
    (date(2022, 3, 1), date(2022, 3, 10)),
    (date(2024, 5, 10), date(2024, 5, 20)),
    (date(2026, 6, 1), date(2026, 6, 30)),
]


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
    assert _ANCHORED.first_day(day, _SPANS) == first


def test_without_episodes_the_window_ends_on_the_day() -> None:
    """No known episode: the window is the 48 months ending on the day."""
    assert _ANCHORED.first_day(date(2026, 6, 3)) == date(2022, 6, 4)


_YEAR = ComportoWindow(
    seniority_months_from=0, window_months=12, comporto_days=180, anchored=True
)
_CROSSING = [
    (date(2025, 1, 1), date(2025, 5, 30)),
    (date(2025, 12, 1), date(2026, 1, 29)),
    (date(2026, 3, 1), date(2026, 3, 10)),
]


@pytest.mark.parametrize(
    ("day", "first"),
    [
        (date(2025, 12, 31), date(2025, 1, 1)),
        (date(2026, 1, 1), date(2026, 1, 1)),
        (date(2026, 1, 29), date(2026, 1, 1)),
        (date(2026, 3, 5), date(2026, 1, 1)),
    ],
)
def test_an_illness_over_the_end_opens_the_next_arc_that_day(
    day: date, first: date
) -> None:
    """The year from 1 January 2025 ends on 1 January 2026, mid-illness."""
    assert _YEAR.first_day(day, _CROSSING) == first


def test_a_day_without_an_episode_after_the_arc_opens_its_own() -> None:
    """No recorded sickness after the arc: the day itself anchors."""
    spans = [(date(2025, 1, 1), date(2025, 1, 10))]

    assert _YEAR.first_day(date(2026, 3, 1), spans) == date(2026, 3, 1)


@pytest.mark.parametrize(
    ("day", "months", "first"),
    [
        (date(2026, 1, 1), 36, date(2024, 1, 1)),
        (date(2026, 12, 31), 36, date(2024, 1, 1)),
        (date(2027, 1, 1), 36, date(2025, 1, 1)),
        (date(2026, 7, 5), 12, date(2026, 1, 1)),
    ],
)
def test_a_window_of_calendar_years(day: date, months: int, first: date) -> None:
    """FISM art. 69: three "anni solari", the last that of the day."""
    window = ComportoWindow(
        seniority_months_from=0,
        window_months=months,
        comporto_days=365,
        calendar_years=True,
    )

    assert window.first_day(day, _SPANS) == first
