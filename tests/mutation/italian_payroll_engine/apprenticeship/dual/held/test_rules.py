"""The held advancement reads the previous contract and school year."""

import pytest

from italian_payroll_engine.apprenticeship.dual.held.rules import held
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError


def test_held_advancement_uses_the_previous_school_year() -> None:
    """Month 30, school year 3 reads as month 18, school year 2."""
    ccnl = load_ccnl("metalmeccanico-artigianato")
    track = next(t for t in ccnl.dual_apprenticeship if t.name == "primo_livello")
    apprentice = Apprentice(30, school_year=3, advancement_held=True)
    result = held(track, apprentice, ccnl)
    assert result.months_elapsed == 18
    assert result.school_year == 2


@pytest.mark.parametrize("missing_rule", [True, False])
def test_rejected_hold_context(missing_rule: bool) -> None:
    """Both invalid holds expose the same structured error context."""
    slug = "edilizia-ance" if missing_rule else "metalmeccanico-artigianato"
    name = "qualifica_altri" if missing_rule else "primo_livello"
    ccnl = load_ccnl(slug)
    track = next(t for t in ccnl.dual_apprenticeship if t.name == name)
    apprentice = Apprentice(18 if missing_rule else 6, advancement_held=True)
    with pytest.raises(InvalidInputError) as exc:
        held(track, apprentice, ccnl)
    assert exc.value.field == "Apprentice.advancement_held"
    assert exc.value.feature == "apprenticeship"
    assert exc.value.ruleset == slug


def test_first_year_error_explains_why_hold_is_invalid() -> None:
    """The first year has no earlier rate to retain."""
    ccnl = load_ccnl("metalmeccanico-artigianato")
    track = next(t for t in ccnl.dual_apprenticeship if t.name == "primo_livello")
    with pytest.raises(InvalidInputError) as exc:
        held(track, Apprentice(6, advancement_held=True), ccnl)
    assert str(exc.value) == (
        "the first year of the apprenticeship has no previous rate to keep"
    )
