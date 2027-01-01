"""Catalog summaries preserve level details and applicable tracks."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.services import (
    inspect_ruleset,
    list_contracts,
    list_levels,
    resolve_ccnl,
)
from italian_payroll_engine.errors import (
    DataIntegrityError,
    InvalidInputError,
    UnknownCcnlError,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL


_ID = "agenzie-viaggio-fiavet"


def test_level_description_and_category_are_preserved() -> None:
    """The level 1 description and employment category come from its data."""
    levels = {lv.code: lv for lv in list_levels(BundledKnowledgeRepository(), _ID)}
    assert (
        levels["1"].description
        == "Level 1 — Conceptual employee with managerial functions"
    )
    assert levels["1"].category == "impiegato"


def test_ceased_level_keeps_its_end_date() -> None:
    """Federdat level F ends on 1 July 2026."""
    levels = {
        lv.code: lv
        for lv in list_levels(
            BundledKnowledgeRepository(), "vigilanza-privata-federdat-sf"
        )
    }
    assert levels["F"].valid_until == date(2026, 7, 1)


def test_tracks_are_selected_by_destination() -> None:
    """Level 3 has the standard and reservations tracks, not level 6's track."""
    levels = {lv.code: lv for lv in list_levels(BundledKnowledgeRepository(), _ID)}
    assert levels["3"].apprenticeship_tracks == ("standard", "reservations_operator")


def test_only_named_tracks_for_the_destination_are_listed() -> None:
    """The reservations track is named-only and applies to level 3, not 6."""
    levels = {lv.code: lv for lv in list_levels(BundledKnowledgeRepository(), _ID)}
    assert levels["3"].named_tracks == ("reservations_operator",)
    assert levels["6"].named_tracks == ()


def test_ladder_is_preserved_in_summary() -> None:
    """The sales operators belong to their own career ladder."""
    levels = {
        lv.code: lv
        for lv in list_levels(BundledKnowledgeRepository(), "terziario-confesercenti")
    }
    assert levels["OV1"].ladder == "operatori_vendita"


class _UppercaseLadderRepository(BundledKnowledgeRepository):
    """A valid contract with an alphabetically early named ladder."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the contract with one named ladder renamed.

        Returns:
            The contract with a distinct ladder name.
        """
        ccnl = super().load_ccnl(ccnl_id)
        levels = tuple(
            lv.model_copy(update={"ladder": "A"}) if lv.ladder else lv
            for lv in ccnl.levels
        )
        return ccnl.model_copy(update={"levels": levels})


def test_ordinary_ladder_precedes_uppercase_named_ladder() -> None:
    """Ordinary levels precede a named ladder even when its name sorts early."""
    levels = list_levels(_UppercaseLadderRepository(), "terziario-confesercenti")
    ladders = [lv.ladder for lv in levels]
    assert ladders.index(None) < ladders.index("A")
    assert all(ladder is None for ladder in ladders[: ladders.index("A")])


def test_list_contracts_filters_by_family() -> None:
    """The construction family includes Ance but excludes metalworking."""
    ids = {
        s.ccnl_id
        for s in list_contracts(BundledKnowledgeRepository(), family="edilizia")
    }
    assert "edilizia-ance" in ids
    assert "metalmeccanico-federmeccanica" not in ids


def test_resolve_cnel_code_loads_its_contract() -> None:
    """CNEL code C011 resolves to the Federmeccanica contract."""
    ccnl = resolve_ccnl(BundledKnowledgeRepository(), "C011")
    assert ccnl.meta.ccnl_id == "metalmeccanico-federmeccanica"


def test_inspect_ruleset_returns_contract_identity() -> None:
    """Inspection returns the requested contract's ruleset identity."""
    assurance = inspect_ruleset(
        BundledKnowledgeRepository(), "metalmeccanico-federmeccanica"
    )
    assert assurance.id == "ccnl/metalmeccanico-federmeccanica"


class _NoRulesetRepository(BundledKnowledgeRepository):
    """Repository supplying a contract without its optional ruleset identity."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the requested contract without an identity.

        Returns:
            The contract with no ruleset identity.
        """
        return super().load_ccnl(ccnl_id).model_copy(update={"ruleset": None})


def test_inspect_missing_ruleset_raises_integrity_error() -> None:
    """A contract without a ruleset identity cannot be inspected."""
    with pytest.raises(DataIntegrityError):
        inspect_ruleset(_NoRulesetRepository(), _ID)


def test_inspect_missing_ruleset_explains_the_contract() -> None:
    """The integrity message names the contract lacking an identity."""
    with pytest.raises(DataIntegrityError) as exc:
        inspect_ruleset(_NoRulesetRepository(), _ID)
    assert str(exc.value) == "CCNL 'agenzie-viaggio-fiavet' records no ruleset identity"


def test_inspect_missing_ruleset_suggests_data_fix() -> None:
    """The integrity error tells the caller how to restore the identity."""
    with pytest.raises(DataIntegrityError) as exc:
        inspect_ruleset(_NoRulesetRepository(), _ID)
    assert exc.value.remediation == "add the ruleset block to the CCNL data file"


def test_period_excludes_level_on_its_end_date() -> None:
    """Level F ceases on 1 July 2026, exclusive of that day."""
    repo = BundledKnowledgeRepository()
    contract = "vigilanza-privata-federdat-sf"
    june = {lv.code for lv in list_levels(repo, contract, period=PeriodId(2026, 6))}
    july = {lv.code for lv in list_levels(repo, contract, period=PeriodId(2026, 7))}
    assert "F" in june
    assert "F" not in july


def test_unknown_slug_raises_discovery_error() -> None:
    """An absent slug falls back to discovery and raises its typed error."""
    with pytest.raises(UnknownCcnlError):
        resolve_ccnl(BundledKnowledgeRepository(), "no-such-ccnl")


def test_invalid_identifier_reports_field_and_feature() -> None:
    """Invalid identifier errors identify the catalog and offending field."""
    with pytest.raises(InvalidInputError) as exc:
        resolve_ccnl(BundledKnowledgeRepository(), cast("str", None))
    assert exc.value.feature == "catalog"
    assert exc.value.field == "ccnl_id"
