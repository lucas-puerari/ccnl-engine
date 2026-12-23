"""Esercizi cinematografici art. 64: the absences both sickness counts leave out.

Hospital stays, the stated therapy days and, up to 90 days over the window,
the episodes of a grave pathology longer than a month; each day once.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.sickness.cumulation.exclusions import CountExclusions, excluded_days
from ccnl_engine.sickness.models import SicknessEpisode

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
