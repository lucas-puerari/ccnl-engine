"""Unimatica-Confapi: the short absences the sickness counts add once more.

Agreement of 9 July 2018, p. 76: "I periodi di assenza non superiori a 3
giorni vengono computati in misura doppia [...] Sono fatti salvi i primi 4
eventi nell'ambito del periodo di comporto", the hospital stays and the
therapies apart.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.doubling.rules import (
    doubled_window_days,
)
from italian_payroll_engine.sickness.cumulation.exclusions.rules import excluded_days
from italian_payroll_engine.sickness.models import SicknessEpisode

_RULES = load_ccnl("informatica-pmi-unimatica").work_rules
assert _RULES is not None
assert _RULES.sickness_rules is not None
_CUMULATION = _RULES.sickness_rules.cumulation
assert _CUMULATION is not None
_RULE, _OTHER = _CUMULATION.short_doubled, _CUMULATION.excluded_from_counts
_FIRST, _LAST = date(2025, 1, 1), date(2025, 12, 31)


def _episode(
    first: date,
    days: int,
    *,
    stays: tuple[tuple[date, date], ...] = (),
    therapy: tuple[date, ...] = (),
) -> SicknessEpisode:
    return SicknessEpisode(
        f"e{first.isoformat()}",
        first,
        first + timedelta(days=days - 1),
        hospital_stays=stays,
        excluded_comporto_days=therapy,
    )


def _monthly(*days: int) -> list[SicknessEpisode]:
    return [_episode(date(2025, m, 10), n) for m, n in enumerate(days, start=1)]


@pytest.mark.parametrize(
    ("days", "expected"),
    [
        pytest.param((3, 3, 3, 3), 0, id="four-are-saved"),
        pytest.param((3, 3, 3, 3, 2), 2, id="the-fifth"),
        pytest.param((1, 1, 1, 1, 3, 2), 5, id="fifth-and-sixth"),
        pytest.param((3, 3, 3, 3, 4), 0, id="four-days-are-not-short"),
        pytest.param((9, 9, 9, 9, 3, 3), 0, id="long-ones-take-no-place"),
    ],
)
def test_the_short_absences_after_the_fourth(
    days: tuple[int, ...], expected: int
) -> None:
    """In start order, whatever the order they are given in."""
    episodes = _monthly(*days)

    assert doubled_window_days(_RULE, episodes, _FIRST, _LAST) == expected
    assert doubled_window_days(_RULE, episodes[::-1], _FIRST, _LAST) == expected


def test_a_stay_or_a_therapy_is_not_a_short_absence() -> None:
    """It neither counts twice nor takes one of the four places."""
    day = date(2025, 9, 10)
    five = _monthly(3, 3, 3, 3, 3)
    stay = _episode(day, 3, stays=((day, day),))
    therapy = _episode(day, 3, therapy=(day,))

    assert doubled_window_days(_RULE, [*five, stay], _FIRST, _LAST) == 3
    assert doubled_window_days(_RULE, [*five, therapy], _FIRST, _LAST) == 3
    assert doubled_window_days(_RULE, [stay, *five[:4]], _FIRST, _LAST) == 0


def test_the_window_cuts_the_count() -> None:
    """The four places are of the window: an absence before it takes none."""
    five = _monthly(3, 3, 3, 3, 3)

    assert doubled_window_days(_RULE, five, date(2025, 1, 12), _LAST) == 3
    assert doubled_window_days(_RULE, five, date(2025, 1, 13), _LAST) == 0
    assert doubled_window_days(_RULE, five, _FIRST, date(2025, 5, 11)) == 2


def test_nothing_without_the_rule() -> None:
    """A CCNL without the clause counts each day once."""
    assert doubled_window_days(None, _monthly(3, 3, 3, 3, 3), _FIRST, _LAST) == 0


def test_a_long_absence_need_not_be_serious() -> None:
    """The first 90 days of an absence over 30 days; Cinema asks a serious one."""
    other = _OTHER
    assert other is not None

    def left_out(days: int, *, any_illness: bool = True) -> int:
        rule = other.model_copy(update={"any_illness": any_illness})
        return excluded_days(_monthly(days), _FIRST, _LAST, hospital=True, other=rule)

    assert [left_out(n) for n in (30, 31, 120)] == [0, 31, 90]
    assert left_out(120, any_illness=False) == 0
