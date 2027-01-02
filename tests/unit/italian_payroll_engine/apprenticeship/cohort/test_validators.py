"""The apprentices hired before the tracks of today (Edilizia PMI, Art. 94 S)."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.apprenticeship.cohort.validators import require_cohort
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice

pytestmark = pytest.mark.census("edilizia-pmi-confapi-aniem")

_PMI = "edilizia-pmi-confapi-aniem"
_LAST = date(2024, 3, 31)


def _check(
    level: str, hired: date | None, track: str | None = None, ccnl_id: str = _PMI
) -> None:
    ccnl = load_ccnl(ccnl_id)
    require_cohort(ccnl, ccnl.level_by_code(level), Apprentice(30, track=track), hired)


@pytest.mark.parametrize(
    ("level", "track"),
    [
        ("2", "contratto_ante_aprile_2024_livello_2"),
        ("3", "contratto_ante_aprile_2024"),
        ("7", "contratto_ante_aprile_2024"),
    ],
)
def test_an_older_contract_names_its_track(level: str, track: str) -> None:
    """The error says why, of which CCNL, and which name to state."""
    with pytest.raises(MissingRequiredFactError) as raised:
        _check(level, _LAST)
    error = raised.value
    assert str(error).startswith(
        f"CCNL '{_PMI}' pays the apprentices hired before 2024-04-01 by the earlier"
    )
    assert error.feature == "apprenticeship"
    assert error.ruleset == _PMI
    assert error.remediation == f"Set Apprentice.track to '{track}'."


@pytest.mark.parametrize(
    ("level", "hired", "track", "ccnl_id"),
    [
        ("3", date(2024, 4, 1), None, _PMI),
        ("3", None, None, _PMI),
        ("3", _LAST, "contratto_ante_aprile_2024", _PMI),
        ("1", _LAST, None, _PMI),
        ("3", _LAST, None, "edilizia-cooperative-ancpl"),
    ],
    ids=["new", "unknown", "named", "no_track", "other_ccnl"],
)
def test_the_others_pass(
    level: str, hired: date | None, track: str | None, ccnl_id: str
) -> None:
    """Hired from the day, with no start, with a name, or with no older rules."""
    _check(level, hired, track, ccnl_id)


def test_a_first_level_apprentice_is_never_asked_for_the_track() -> None:
    """The pay selection resolves the old percentage track of the dual cohort."""
    ccnl = load_ccnl("studi-professionali-confprofessioni")
    apprentice = Apprentice(30, programme=ApprenticeshipProgramme.FIRST_LEVEL)

    require_cohort(ccnl, ccnl.level_by_code("1"), apprentice, date(2026, 1, 1))
