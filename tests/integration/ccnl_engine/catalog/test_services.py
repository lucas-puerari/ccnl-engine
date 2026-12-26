"""Catalog use cases: list the contracts of a repository and inspect a ruleset."""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.agreement.metadata.review.models import ReviewIndependence
from ccnl_engine.catalog.models import ccnl_axes
from ccnl_engine.catalog.services import (
    inspect_ruleset,
    list_contracts,
    list_levels,
)
from ccnl_engine.errors import DataIntegrityError, UnknownCcnlError
from ccnl_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from ccnl_engine.provenance.ruleset.assurance.models import (
    AssuranceAxes,
    RulesetKind,
)
from ccnl_engine.run.types import PeriodId
from tests.integration.ccnl_engine.catalog.builders import (
    AnonymousCcnlRepository,
)

_METALMECCANICO = "metalmeccanico-federmeccanica"


def test_every_listed_contract_can_be_inspected() -> None:
    """Listing and inspection agree on the tier of every contract."""
    repo = BundledKnowledgeRepository()
    for summary in list_contracts(repo):
        ruleset = inspect_ruleset(repo, summary.ccnl_id)
        assert ruleset.kind is RulesetKind.CCNL
        assert ruleset.readiness is summary.readiness


def test_the_axes_keep_each_kind_of_evidence_apart() -> None:
    """Metalmeccanico is source-checked and externally compared, not signed.

    Chimica is compared with another payroll program alone; a CCNL without a verified
    case (Edilizia artigianato) with nothing; no CCNL of the bundle has a human
    sign-off, every review is an AI review.
    """
    repo = BundledKnowledgeRepository()

    assert inspect_ruleset(repo, _METALMECCANICO).axes == AssuranceAxes(
        source_checked=True,
        externally_compared=True,
        program_compared=False,
        human_signed_off=False,
    )
    chimica = inspect_ruleset(repo, "chimica-farmaceutica-federchimica")
    assert chimica.axes == AssuranceAxes(
        source_checked=True,
        externally_compared=False,
        program_compared=True,
        human_signed_off=False,
    )
    building = ccnl_axes(repo.load_ccnl("edilizia-artigianato-cna"))
    assert not building.externally_compared
    assert not building.program_compared
    assert not any(
        inspect_ruleset(repo, s.ccnl_id).axes.human_signed_off  # type: ignore[union-attr]
        for s in list_contracts(repo)
    )


def test_a_human_review_independent_of_the_extraction_signs_off() -> None:
    """Only ``independence`` ``human`` sets the sign-off, not the reviewer kind."""
    ccnl = BundledKnowledgeRepository().load_ccnl(_METALMECCANICO)
    last = ccnl.verification.reviews[-1]
    signed = last.model_copy(update={"independence": ReviewIndependence.HUMAN})
    verification = ccnl.verification.model_copy(
        update={"reviews": (*ccnl.verification.reviews[:-1], signed)}
    )

    assert not ccnl_axes(ccnl).human_signed_off
    assert ccnl_axes(
        ccnl.model_copy(update={"verification": verification})
    ).human_signed_off


def test_slug_and_cnel_code_name_the_same_ruleset() -> None:
    """A CCNL is found by slug or by CNEL code."""
    repo = BundledKnowledgeRepository()
    by_slug = inspect_ruleset(repo, _METALMECCANICO)

    assert by_slug.id == f"ccnl/{_METALMECCANICO}"
    assert inspect_ruleset(repo, "C011") == by_slug


def test_a_filename_names_no_ccnl() -> None:
    """A slug with ``.json`` is a filename, not a CCNL id."""
    with pytest.raises(UnknownCcnlError):
        inspect_ruleset(BundledKnowledgeRepository(), f"{_METALMECCANICO}.json")


def test_levels_are_listed_in_the_order_of_the_data() -> None:
    """Every level of the CCNL, each code as ``Employment`` takes it."""
    repo = BundledKnowledgeRepository()
    levels = list_levels(repo, _METALMECCANICO)

    assert levels == list_levels(repo, "C011")
    assert len({level.code for level in levels}) == len(levels)
    assert "C3" in {level.code for level in levels}


def test_unknown_ccnl_is_a_typed_error() -> None:
    """An unknown id raises the public discovery error."""
    with pytest.raises(UnknownCcnlError):
        inspect_ruleset(BundledKnowledgeRepository(), "no-such-ccnl")


def test_a_ccnl_without_identity_is_a_data_integrity_error() -> None:
    """A ruleset nothing identifies cannot be inspected."""
    with pytest.raises(DataIntegrityError, match="no ruleset identity"):
        inspect_ruleset(AnonymousCcnlRepository(), _METALMECCANICO)


def test_a_ladder_of_its_own_follows_the_ordinary_one() -> None:
    """Confesercenti: VII to Q, then the operatori di vendita OV2 and OV1."""
    levels = list_levels(BundledKnowledgeRepository(), "terziario-confesercenti")
    assert [lv.code for lv in levels][-3:] == ["Q", "OV2", "OV1"]
    assert {lv.ladder for lv in levels[-2:]} == {"operatori_vendita"}
    assert levels[0].ladder is None


_FEDERDAT_SF = "vigilanza-privata-federdat-sf"
_ASSOPELLETTIERI = "pelli-cuoio-industria-assopellettieri"


def _codes(ccnl_id: str, period: PeriodId | None = None) -> list[str]:
    repo = BundledKnowledgeRepository()
    return [lv.code for lv in list_levels(repo, ccnl_id, period=period)]


def test_every_level_carries_the_day_it_ceases() -> None:
    """Federdat F ceases on 1 July 2026; E has no end."""
    levels = {
        lv.code: lv for lv in list_levels(BundledKnowledgeRepository(), _FEDERDAT_SF)
    }

    assert levels["F"].valid_until == date(2026, 7, 1)
    assert levels["E"].valid_until is None


def test_without_a_period_the_ceased_levels_are_listed_too() -> None:
    """No period: every level of the data, for the replay of past periods."""
    assert "F" in _codes(_FEDERDAT_SF)
    assert "1" in _codes(_ASSOPELLETTIERI)


def test_a_period_before_the_end_lists_the_level() -> None:
    """June 2026 is the last competence month in which F is paid."""
    assert "F" in _codes(_FEDERDAT_SF, PeriodId(2026, 6))


def test_the_period_of_the_end_drops_the_level() -> None:
    """From July 2026 F is gone; the other levels stay."""
    codes = _codes(_FEDERDAT_SF, PeriodId(2026, 7))

    assert "F" not in codes
    assert "E" in codes
    assert codes == [c for c in _codes(_FEDERDAT_SF) if c != "F"]


def test_a_historical_period_retrieves_the_ceased_level() -> None:
    """Assopellettieri 1 ceases on 1 January 2024: December 2023 still has it."""
    assert "1" in _codes(_ASSOPELLETTIERI, PeriodId(2023, 12))
    assert "1" not in _codes(_ASSOPELLETTIERI, PeriodId(2024, 1))
