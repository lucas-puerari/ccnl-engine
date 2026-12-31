"""Gomma Plastica art. 2 c. 8: the hiring contract states the level, within two below.

The apprentice to H or G classified at level I moves to H after 12 months.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.apprenticeship.rules import apprentice_pay_level
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError

_GOMMA = load_ccnl("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("destination", "months", "below", "level"),
    [
        ("E", 5, 2, "G"),
        ("E", 30, 1, "F"),
        ("E", 5, 3, "G"),
        ("G", 5, 2, "I"),
        ("G", 13, 2, "H"),
        ("H", 5, 1, "I"),
        ("H", 13, 1, "H"),
    ],
)
def test_the_stated_level_within_the_cap(
    destination: str, months: int, below: int, level: str
) -> None:
    """The stated levels below, at most the period's."""
    employment = Apprentice(months_elapsed=months, levels_below=below)
    assert apprentice_pay_level(_GOMMA, destination, employment) == level


def test_the_level_must_be_stated() -> None:
    """A track the contract states needs Apprentice.levels_below."""
    with pytest.raises(InvalidInputError, match="levels_below"):
        apprentice_pay_level(_GOMMA, "E", Apprentice(months_elapsed=1))


def test_a_negative_level_is_rejected() -> None:
    """The levels below are not negative."""
    with pytest.raises(InvalidInputError, match="levels_below"):
        Apprentice(months_elapsed=1, levels_below=-1)


def test_another_ccnl_ignores_the_stated_level() -> None:
    """Terziario Confesercenti sets the periods itself."""
    terziario = load_ccnl("terziario-confesercenti")
    stated = Apprentice(months_elapsed=1, track="standard", levels_below=0)
    plain = Apprentice(months_elapsed=1, track="standard")
    assert apprentice_pay_level(terziario, "IV", stated) == apprentice_pay_level(
        terziario, "IV", plain
    )
