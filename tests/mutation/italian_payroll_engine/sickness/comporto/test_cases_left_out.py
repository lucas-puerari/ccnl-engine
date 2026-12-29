"""Whole cases out of the comporto (Logistica cooperative art. 63 A cc. 12-13)."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.sickness.comporto.models import (
    ComportoCases,
    ComportoWindow,
)
from italian_payroll_engine.sickness.comporto.rules import excluded_days
from italian_payroll_engine.sickness.models import SicknessEpisode

_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_STAY = (date(2026, 3, 2), date(2026, 3, 5))


def _window(days: int | None = 7) -> ComportoWindow:
    cases = None if days is None else ComportoCases(convalescence_max_days=days)
    return ComportoWindow(
        seniority_months_from=0,
        comporto_days=365,
        window_months=30,
        cases_left_out=cases,
    )


def _ill(**facts: object) -> SicknessEpisode:
    return SicknessEpisode("S1", date(2026, 2, 20), date(2026, 3, 25), **facts)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("facts", "days"),
    [
        ({}, 0),
        ({"serious_illness": False}, 0),
        ({"serious_illness": True, "hospital_stays": (_STAY,)}, 25),
        ({"hospital_stays": (_STAY,)}, 4),
        (
            {
                "hospital_stays": (_STAY,),
                "convalescence": ((date(2026, 3, 6), date(2026, 3, 25)),),
            },
            11,
        ),
        (
            {
                "hospital_stays": (_STAY,),
                "convalescence": ((date(2026, 3, 6), date(2026, 3, 8)),),
            },
            7,
        ),
        (
            {
                "hospital_stays": (_STAY,),
                "excluded_comporto_days": (
                    date(2026, 2, 28),
                    date(2026, 3, 1),
                    date(2026, 3, 5),
                    date(2026, 3, 20),
                ),
            },
            6,
        ),
    ],
    ids=["none", "stated-not", "serious", "stay", "seven", "shorter", "each-once"],
)
def test_the_days_left_out(facts: dict[str, object], days: int) -> None:
    """The days of March: a day in two cases is left out once."""
    assert excluded_days(_window(), [_ill(**facts)], _FIRST, _LAST) == days


def test_the_days_of_each_episode_add_up() -> None:
    """A stay in each of two."""
    ill = _ill(hospital_stays=(_STAY,))
    assert excluded_days(_window(), [ill, ill], _FIRST, _LAST) == 8


def test_a_window_without_cases_leaves_none_out() -> None:
    """Nor does one whose convalescence counts from the first day."""
    rest = {"convalescence": ((date(2026, 3, 6), date(2026, 3, 25)),)}
    ill = _ill(hospital_stays=(_STAY,), **rest)

    assert excluded_days(_window(None), [ill], _FIRST, _LAST) == 0
    assert excluded_days(_window(0), [ill], _FIRST, _LAST) == 4
