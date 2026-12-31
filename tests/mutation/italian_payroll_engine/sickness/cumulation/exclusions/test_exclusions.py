"""Esercizi cinematografici art. 64: the absences both sickness counts leave out.

Hospital stays, the stated therapy days and, up to 90 days over the window,
the episodes of a grave pathology longer than a month; each day once.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.exclusions.rules import (
    CountExclusions,
    excluded_days,
    therapy_in_full,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_RULES = load_ccnl("esercizi-cinematografici-anec").work_rules
assert _RULES is not None
_SICKNESS = _RULES.sickness_rules
assert _SICKNESS is not None
assert _SICKNESS.cumulation is not None
_OTHER = _SICKNESS.cumulation.excluded_from_counts
_FIRST, _LAST = date(2025, 1, 1), date(2026, 12, 31)


def _episode(
    first: date,
    last: date,
    *,
    serious: bool = False,
    stays: tuple[tuple[date, date], ...] = (),
    therapy: tuple[date, ...] = (),
) -> SicknessEpisode:
    return SicknessEpisode(
        f"e{first.isoformat()}",
        first,
        last,
        hospital_stays=stays,
        serious_illness=serious,
        excluded_comporto_days=therapy,
    )


def test_the_clause_is_encoded() -> None:
    """Therapy days, more than 30 days, 90 at most."""
    assert _OTHER is not None
    assert (
        _OTHER.therapy_days,
        _OTHER.serious_after_days,
        _OTHER.serious_max_days,
    ) == (
        True,
        30,
        90,
    )


def test_hospital_and_therapy_days_count_once() -> None:
    """Stay 3-7 March (5 days), therapy on 6 and 20 March: 6 days."""
    episode = _episode(
        date(2026, 3, 1),
        date(2026, 3, 31),
        stays=((date(2026, 3, 3), date(2026, 3, 7)),),
        therapy=(date(2026, 3, 6), date(2026, 3, 20)),
    )
    assert excluded_days((episode,), _FIRST, _LAST, hospital=True, other=_OTHER) == 6
    assert excluded_days((episode,), _FIRST, _LAST, hospital=True, other=None) == 5


def test_long_serious_episodes_up_to_ninety_days() -> None:
    """Two grave episodes of 61 and 59 days: 90 left out, the earliest first.

    A grave episode of 30 days is not 'superiore ad un mese'; an ordinary
    illness of 61 days is not grave.
    """
    first = _episode(date(2025, 3, 1), date(2025, 4, 30), serious=True)
    second = _episode(date(2026, 1, 1), date(2026, 2, 28), serious=True)
    short = _episode(date(2026, 6, 1), date(2026, 6, 30), serious=True)
    plain = _episode(date(2026, 9, 1), date(2026, 10, 31))
    episodes = (second, first, short, plain)
    assert excluded_days(episodes, _FIRST, _LAST, hospital=True, other=_OTHER) == 90


def test_without_therapy_days_only_the_serious_episodes() -> None:
    """A clause without therapy days ignores them."""
    other = CountExclusions.model_validate(
        _OTHER.model_dump() | {"therapy_days": False}  # type: ignore[union-attr]
    )
    episode = _episode(date(2026, 3, 1), date(2026, 3, 31), therapy=(date(2026, 3, 6),))
    assert excluded_days((episode,), _FIRST, _LAST, hospital=False, other=other) == 0


def test_the_stated_days_alone() -> None:
    """Autoscuole art. 23 A c. 8: the days of T.B.C., no serious illness."""
    assert _OTHER is not None
    stated = CountExclusions(therapy_days=True, provenance=_OTHER.provenance)
    serious = _episode(date(2026, 1, 1), date(2026, 2, 28), serious=True)
    illness = _episode(
        date(2026, 3, 1),
        date(2026, 3, 31),
        therapy=(date(2026, 3, 6), date(2026, 3, 20)),
    )
    episodes = (serious, illness)

    assert excluded_days(episodes, _FIRST, _LAST, hospital=False, other=stated) == 2


@pytest.mark.parametrize(
    ("after", "most"), [(None, 90), (30, 0)], ids=["no-start", "no-maximum"]
)
def test_the_days_of_a_serious_illness_go_together(
    after: int | None, most: int
) -> None:
    """A maximum without the length of the episode, or the contrary."""
    assert _OTHER is not None
    with pytest.raises(ValidationError, match="go together"):
        CountExclusions(
            serious_after_days=after,
            serious_max_days=most,
            provenance=_OTHER.provenance,
        )


def test_certified_days_can_stay_in_the_pay_count() -> None:
    """The option protects a therapy day without removing it from the pay count."""
    assert _OTHER is not None
    only_comporto = _OTHER.model_copy(update={"therapy_comporto_only": True})
    day = date(2026, 3, 6)
    episodes = (_episode(day, day, therapy=(day,)),)
    assert excluded_days(episodes, day, day, hospital=False, other=only_comporto) == 1
    assert (
        excluded_days(
            episodes, day, day, hospital=False, other=only_comporto, for_pay=True
        )
        == 0
    )
    assert (
        excluded_days(episodes, day, day, hospital=False, other=_OTHER, for_pay=True)
        == 1
    )


def test_a_therapy_day_in_full_needs_the_clause_and_the_day() -> None:
    """Only a stated day of a CCNL that pays it whole."""
    assert _OTHER is not None
    whole = _OTHER.model_copy(update={"therapy_in_full": True})
    day, other_day = date(2026, 3, 6), date(2026, 3, 7)
    episode = _episode(date(2026, 3, 1), date(2026, 3, 31), therapy=(day,))
    plain = _episode(date(2026, 3, 1), date(2026, 3, 31))

    assert therapy_in_full(whole, episode, day)
    assert not therapy_in_full(whole, episode, other_day)
    assert not therapy_in_full(whole, plain, day)
    assert not therapy_in_full(_OTHER, episode, day)
    assert not therapy_in_full(None, episode, day)


def test_therapies_in_full_are_therapies_left_out() -> None:
    """The pay in full needs the days out of the counts."""
    assert _OTHER is not None
    data = _OTHER.model_dump() | {"therapy_days": False, "therapy_in_full": True}

    with pytest.raises(ValidationError, match="therapy_in_full needs therapy_days"):
        CountExclusions.model_validate(data)


@pytest.mark.parametrize(
    ("first", "last", "calendar", "working"),
    [
        pytest.param(_FIRST, _LAST, 90, 65, id="the-maximum-inside-the-third"),
        pytest.param(date(2025, 3, 1), date(2025, 4, 10), 41, 29, id="cut-both-ends"),
        pytest.param(date(2025, 4, 25), date(2025, 6, 9), 11, 7, id="over-a-gap"),
        pytest.param(date(2026, 1, 1), _LAST, 0, 0, id="after-them-all"),
    ],
)
def test_long_illnesses_are_measured_by_stretch(
    first: date, last: date, calendar: int, working: int
) -> None:
    """The first 90 days of three long illnesses, as one day at a time counts them.

    10 February to 20 March is 39 days, 21 March to 30 April 41, 5 June to 31
    July 57: 80 days and 10 of the third, 58 weekdays and 7.  The 20 days of
    August are too few.  Over the gap: 25 to 30 April and 5 to 9 June, 6 + 5 days,
    4 + 3 weekdays.
    """
    episodes = [
        _episode(date(2025, 6, 5), date(2025, 7, 31), serious=True),
        _episode(date(2025, 2, 10), date(2025, 3, 20), serious=True),
        _episode(date(2025, 3, 21), date(2025, 4, 30), serious=True),
        _episode(date(2025, 8, 1), date(2025, 8, 20), serious=True),
    ]

    def weekdays(start: date, end: date) -> int:
        days = (start + timedelta(days=n) for n in range((end - start).days + 1))
        return sum(day.weekday() < 5 for day in days)

    found = excluded_days(episodes, first, last, hospital=True, other=_OTHER)
    counted = excluded_days(
        episodes, first, last, hospital=True, other=_OTHER, days=weekdays
    )

    assert (found, counted) == (calendar, working)
