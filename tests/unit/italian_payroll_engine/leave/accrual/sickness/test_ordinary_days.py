"""The sick days that are no work toward the reduction hours."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.leave.accrual.sickness.services import ordinary_sick_days
from italian_payroll_engine.sickness.models import SicknessEpisode

_START = date(2026, 1, 5)
_STAY = ((date(2026, 1, 7), date(2026, 1, 9)),)


def _ill(
    days: int,
    stays: tuple[tuple[date, date], ...] | None = None,
    therapy: tuple[date, ...] | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        "ill",
        _START,
        _START + timedelta(days=days - 1),
        hospital_stays=stays,
        excluded_comporto_days=therapy,
    )


def _days(first: int, last: int) -> frozenset[date]:
    return frozenset(date(2026, 1, n) for n in range(first, last + 1))


def test_every_day_of_an_illness_from_the_first_to_the_last() -> None:
    """Three days from Monday 5 January; another event of the run has none."""
    assert ordinary_sick_days((_ill(3),)) == _days(5, 7)
    assert ordinary_sick_days(("another event", _ill(1))) == _days(5, 5)
    assert ordinary_sick_days(()) == frozenset()


@pytest.mark.parametrize(
    ("days", "stays", "counted"),
    [
        (149, _STAY, 149),
        (150, _STAY, 0),
        (151, _STAY, 0),
        (150, None, 150),
        (150, (), 150),
    ],
)
def test_a_long_illness_with_a_stay_in_hospital_is_work(
    days: int, stays: tuple[tuple[date, date], ...] | None, counted: int
) -> None:
    """At least 150 days and a stay: both, or every day is of ordinary illness."""
    assert len(ordinary_sick_days((_ill(days, stays),))) == counted


def test_the_days_of_a_therapy_are_work() -> None:
    """The therapy days leave the others of the illness, and later illnesses."""
    therapy = (date(2026, 1, 6),)
    later = SicknessEpisode("later", date(2026, 1, 20), date(2026, 1, 20))
    long = _ill(150, _STAY)
    assert ordinary_sick_days((_ill(3, None, therapy), long, later)) == {
        date(2026, 1, 5),
        date(2026, 1, 7),
        date(2026, 1, 20),
    }
