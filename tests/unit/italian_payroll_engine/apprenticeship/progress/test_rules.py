"""Which half of the apprenticeship an apprentice is in."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.progress.rules import (
    in_second_half,
    request_half,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_COMMERCIO = load_ccnl("commercio-confcommercio")


@pytest.mark.parametrize(
    ("level", "track", "months", "expected"),
    [
        ("4", "livelli_2_5", 17, False),
        ("4", "livelli_2_5", 18, True),
        ("6", "livello_6", 11, False),
        ("6", "livello_6", 12, True),
        ("4", "tabella_b_42_mesi", 20, False),
        ("4", "tabella_b_42_mesi", 21, True),
        ("2", "farmacista_parafarmacia", 17, False),
        ("2", "farmacista_parafarmacia", 18, True),
    ],
)
def test_half_of_the_track(
    level: str, track: str, months: int, *, expected: bool
) -> None:
    """36 months for levels II-V, 24 for VI, 42 for the Tabella B of IV."""
    contract = Apprentice(months_elapsed=months, track=track)

    assert in_second_half(_COMMERCIO, level, contract) is expected


@pytest.mark.parametrize(("months", "expected"), [(17, False), (18, True)])
def test_a_track_of_no_stated_length(months: int, *, expected: bool) -> None:
    """Confesercenti: the last period, the destination level, starts at 36."""
    ccnl = load_ccnl("terziario-confesercenti")
    contract = Apprentice(months_elapsed=months, track="standard")

    assert in_second_half(ccnl, "IV", contract) is expected


def test_a_percentage_track_has_no_half() -> None:
    """A track paid as a share of the destination has no half to read."""
    ccnl = load_ccnl("tessile-moda-artigianato-confartigianato")
    track = next(t for t in ccnl.apprenticeship if t.type == "percentage")
    contract = Apprentice(months_elapsed=10, track=track.name)

    assert in_second_half(ccnl, track.destination_levels[0], contract) is None


@pytest.mark.parametrize(
    "contract",
    [
        Permanent(),
        Apprentice(months_elapsed=20, programme=ApprenticeshipProgramme.FIRST_LEVEL),
    ],
)
def test_no_half_for_other_contracts(contract: object) -> None:
    """A permanent worker, or a first-level apprentice paid on its hours."""
    request = SimpleNamespace(contract_type=contract, level_code="4", category=None)

    assert request_half(_COMMERCIO, cast("PeriodCalculationRequest", request)) is None


def test_a_professionalising_apprentice_has_a_half() -> None:
    """The request of an apprentice to level IV after 20 months."""
    contract = Apprentice(months_elapsed=20, track="livelli_2_5")
    request = SimpleNamespace(contract_type=contract, level_code="4", category=None)

    assert request_half(_COMMERCIO, cast("PeriodCalculationRequest", request)) is True


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(("months", "expected"), [(5, False), (6, True)])
def test_the_category_picks_the_track(
    category: WorkerCategory, months: int, *, expected: bool
) -> None:
    """Consorzi agricoli level 6 has a track for each category, 12 months long."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    contract = Apprentice(months_elapsed=months)
    request = SimpleNamespace(contract_type=contract, level_code="6", category=category)

    assert in_second_half(ccnl, "6", contract, category) is expected
    assert request_half(ccnl, cast("PeriodCalculationRequest", request)) is expected
