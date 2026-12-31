"""The Tabella B apprentices of DMO, Terziario Confesercenti and Commercio.

48 months for the profiles ending at levels II and III, 42 for those ending at
level IV; "2 livelli inferiori [...] per la prima metà del periodo di
apprendistato", "1 livello inferiore [...] per la seconda metà" (DMO Art. 46,
Terziario and Commercio Art. 53).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.apprenticeship.completion.rules import completed_contract
from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.errors import OutOfScopeError

if TYPE_CHECKING:
    from decimal import Decimal

_DAY = date(2026, 6, 1)


def _base(slug: str, level: str, months: int, track: str | None) -> Decimal:
    ccnl = load_ccnl(slug)
    chain, _, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code(level),
        Apprentice(months_elapsed=months, track=track),
        0,
        frozenset(),
        _DAY,
    )
    return chain.base


def _month_start(hired: date, elapsed: int) -> date:
    return date(hired.year + elapsed // 12, elapsed % 12 + 1, 1)


def _minimum(slug: str, level: str) -> Decimal | None:
    return load_ccnl(slug).level_by_code(level).base_salary.value_at(_DAY)


@pytest.mark.parametrize("slug", ["dmo-federdistribuzione", "terziario-confesercenti"])
@pytest.mark.parametrize(
    ("level", "track", "months", "paid_at"),
    [
        ("II", "tabella_b_48_mesi", 23, "IV"),
        ("II", "tabella_b_48_mesi", 24, "III"),
        ("III", "tabella_b_48_mesi", 47, "IV"),
        ("IV", "tabella_b_42_mesi", 20, "VI"),
        ("IV", "tabella_b_42_mesi", 21, "V"),
    ],
)
def test_the_long_profile_halves_its_own_duration(
    slug: str, level: str, track: str, months: int, paid_at: str
) -> None:
    """Two levels below for half the track, one below for the other half."""
    assert _base(slug, level, months, track) == _minimum(slug, paid_at)


@pytest.mark.parametrize(
    ("level", "track", "months"),
    [("III", "tabella_b_48_mesi", 48), ("IV", "tabella_b_42_mesi", 42)],
)
def test_the_end_of_the_long_profile(level: str, track: str, months: int) -> None:
    """DMO pays the level of destination once the training is over."""
    ccnl = load_ccnl("dmo-federdistribuzione")
    hired = date(2022, 1, 1)
    over, last = (
        completed_contract(
            ccnl,
            ccnl.level_by_code(level),
            Apprentice(elapsed, track=track, suspension_days=()),
            _month_start(hired, elapsed),
            hired,
        )
        for elapsed in (months, months - 1)
    )

    assert isinstance(over, Permanent)
    assert isinstance(last, Apprentice)


@pytest.mark.parametrize("slug", ["dmo-federdistribuzione", "terziario-confesercenti"])
def test_a_level_with_a_long_track_needs_the_track(slug: str) -> None:
    """Levels II, III and IV have two tracks: the profile picks one."""
    with pytest.raises(OutOfScopeError, match="several apprenticeship tracks"):
        _base(slug, "IV", 0, None)


@pytest.mark.parametrize(
    ("level", "track", "months", "paid_at"),
    [
        ("2", "tabella_b_48_mesi", 23, "4"),
        ("3", "tabella_b_48_mesi", 24, "4"),
        ("4", "tabella_b_42_mesi", 20, "6"),
        ("4", "tabella_b_42_mesi", 41, "5"),
    ],
)
def test_commercio_halves_the_long_profiles_too(
    level: str, track: str, months: int, paid_at: str
) -> None:
    """Commercio Art. 68 (PDF pp. 82-83), its levels coded 2 to 7."""
    slug = "commercio-confcommercio"
    assert _base(slug, level, months, track) == _minimum(slug, paid_at)


@pytest.mark.parametrize(
    ("months", "track", "paid_at"),
    [
        (0, "farmacista_parafarmacia", "2"),
        (35, "farmacista_parafarmacia", "2"),
        (0, "livelli_2_5", "4"),
    ],
)
def test_the_farmacista_di_parafarmacia_is_paid_at_the_second_level(
    months: int, track: str, paid_at: str
) -> None:
    """Accordo 31/10/2024: the second level "per tutta la durata dei 36 mesi"."""
    slug = "commercio-confcommercio"
    assert _base(slug, "2", months, track) == _minimum(slug, paid_at)
