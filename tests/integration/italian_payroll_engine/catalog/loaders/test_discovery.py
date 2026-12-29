"""Tests for CCNL discovery: list_contracts, get_ccnl, search_ccnls."""

from __future__ import annotations

from dataclasses import replace

import pytest

from italian_payroll_engine.catalog.loaders import (
    CcnlId,
    ContractSummary,
    _load_all,
    get_ccnl,
    list_contracts,
    load_ccnl,
    resolve_contract,
    search_ccnls,
)
from italian_payroll_engine.errors import UnknownCcnlError


class TestListContracts:
    """list_contracts returns a sorted tuple of all bundled CCNLs."""

    def test_returns_tuple(self) -> None:
        """list_contracts returns a tuple."""
        result = list_contracts()
        assert isinstance(result, tuple)

    def test_non_empty(self) -> None:
        """At least one CCNL is bundled."""
        assert len(list_contracts()) > 0

    def test_elements_are_contract_summaries(self) -> None:
        """Every element is a ContractSummary instance."""
        for item in list_contracts():
            assert isinstance(item, ContractSummary)

    def test_sorted_by_ccnl_id(self) -> None:
        """Results are sorted alphabetically by ccnl_id."""
        ids = [info.ccnl_id for info in list_contracts()]
        assert ids == sorted(ids)

    def test_summary_fields_non_empty(self) -> None:
        """ccnl_id, name, and cnel_code are all non-empty strings."""
        for info in list_contracts():
            assert info.ccnl_id
            assert info.name
            assert info.cnel_code

    def test_readiness_is_the_verification_of_the_data_file(self) -> None:
        """The summary tier is the one the loaded CCNL records."""
        for info in list_contracts():
            ccnl = load_ccnl(info.ccnl_id)
            assert info.readiness is ccnl.verification.readiness


class TestGetCcnl:
    """get_ccnl resolves a CCNL by slug or CNEL code."""

    def test_lookup_by_slug(self) -> None:
        """Lookup by ccnl_id slug returns the matching ContractSummary."""
        first = list_contracts()[0]
        found = get_ccnl(first.ccnl_id)
        assert found == first

    def test_a_slug_reads_its_own_file_only(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Naming one CCNL does not load the bundle; every slug resolves so."""
        summaries = list_contracts()

        def _refuse() -> tuple[ContractSummary, ...]:
            raise AssertionError

        monkeypatch.setattr("italian_payroll_engine.catalog.loaders._load_all", _refuse)
        assert [get_ccnl(info.ccnl_id) for info in summaries] == list(summaries)
        with pytest.raises(AssertionError):
            get_ccnl("E042")

    def test_an_identifier_of_another_repository_resolves(self) -> None:
        """A repository may name a CCNL outside the slug shape of the bundle."""
        own = replace(list_contracts()[0], ccnl_id=CcnlId("Own_CCNL"))
        assert resolve_contract((*list_contracts(), own), "Own_CCNL") is own

    def test_lookup_by_cnel_code(self) -> None:
        """Lookup by CNEL code returns the matching ContractSummary."""
        first = list_contracts()[0]
        found = get_ccnl(first.cnel_code)
        assert found == first

    def test_unknown_raises(self) -> None:
        """Unknown identifier raises UnknownCcnlError with the identifier."""
        with pytest.raises(UnknownCcnlError) as exc_info:
            get_ccnl("does-not-exist-xyz")
        assert exc_info.value.ccnl_id == "does-not-exist-xyz"

    def test_suggestions_on_partial_match(self) -> None:
        """Suggestions tuple is a tuple of strings when partial match exists."""
        with pytest.raises(UnknownCcnlError) as exc_info:
            get_ccnl("zzz_no_match_at_all_xyz")
        assert isinstance(exc_info.value.suggestions, tuple)

    def test_shared_cnel_code_names_no_contract(self) -> None:
        """H052 covers three bundled CCNLs of the turismo sector.

        A shared code raises with their slugs instead of returning the first.
        """
        with pytest.raises(UnknownCcnlError) as exc_info:
            get_ccnl("H052")
        assert set(exc_info.value.suggestions) == {
            "agenzie-viaggio-fiavet",
            "turismo-federalberghi",
            "turismo-federalberghi-alberghi-minori",
        }

    def test_slug_of_a_shared_code_resolves(self) -> None:
        """The slug still names the contract whose CNEL code is shared."""
        assert get_ccnl("turismo-federalberghi").cnel_code == "H052"

    def test_every_unique_cnel_code_resolves(self) -> None:
        """A code held by one bundled CCNL resolves to it."""
        codes = [info.cnel_code for info in list_contracts()]
        for info in list_contracts():
            if codes.count(info.cnel_code) == 1:
                assert get_ccnl(info.cnel_code) == info

    def test_returns_contract_summary(self) -> None:
        """get_ccnl returns a ContractSummary with a str ccnl_id."""
        first = list_contracts()[0]
        result = get_ccnl(first.ccnl_id)
        assert isinstance(result, ContractSummary)
        assert isinstance(result.ccnl_id, str)


class TestSearchCcnls:
    """search_ccnls filters by case-insensitive substring match."""

    def test_returns_tuple(self) -> None:
        """Returns a tuple."""
        assert isinstance(search_ccnls(""), tuple)

    def test_empty_query_returns_all(self) -> None:
        """Empty query returns every CCNL."""
        assert len(search_ccnls("")) == len(list_contracts())

    def test_no_match_returns_empty(self) -> None:
        """Query with no match returns an empty tuple."""
        assert search_ccnls("zzz_no_match_xyz") == ()

    def test_case_insensitive(self) -> None:
        """Upper and lower case queries return the same results."""
        first = list_contracts()[0]
        upper = search_ccnls(first.ccnl_id.upper())
        lower = search_ccnls(first.ccnl_id.lower())
        assert set(upper) == set(lower)

    def test_partial_match(self) -> None:
        """3-char prefix of the first ccnl_id matches at least one entry."""
        all_ccnls = list_contracts()
        prefix = all_ccnls[0].ccnl_id[:3]
        matches = search_ccnls(prefix)
        assert len(matches) >= 1


class TestLoadAll:
    """_load_all caches and returns all ContractSummary from the data package."""

    def test_skips_non_json(self) -> None:
        """_load_all runs without error and returns only ContractSummary items."""
        items = _load_all()
        assert all(isinstance(i, ContractSummary) for i in items)

    def test_ccnl_id_is_branded(self) -> None:
        """CcnlId is a str at runtime and round-trips correctly."""
        items = _load_all()
        for item in items:
            assert isinstance(item.ccnl_id, str)
            assert CcnlId(item.ccnl_id) == item.ccnl_id


class TestLoadCcnl:
    """load_ccnl takes a slug, never a filename or a path."""

    @pytest.mark.parametrize(
        "ccnl_id",
        ["metalmeccanico-federmeccanica.json", "../manifest", "C011", "N/A"],
    )
    def test_an_id_that_is_not_a_slug_is_unknown(self, ccnl_id: str) -> None:
        """A filename, a path or a CNEL code never reaches the bundle reader."""
        with pytest.raises(UnknownCcnlError):
            load_ccnl(ccnl_id)
