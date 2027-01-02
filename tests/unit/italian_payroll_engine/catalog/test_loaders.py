"""Discovery and jurisdiction summaries expose the bundled data faithfully."""

from __future__ import annotations

from dataclasses import replace
from typing import cast

import pytest

from italian_payroll_engine.agreement.validity.models import model_window
from italian_payroll_engine.catalog.loaders import (
    CcnlId,
    ContractSummary,
    Jurisdiction,
    _verify_payload,
    contract_summary,
    get_ccnl,
    load_ccnl,
    municipalities,
    regions,
    resolve_contract,
    search_ccnls,
)
from italian_payroll_engine.errors import (
    DataIntegrityError,
    InvalidInputError,
    UnknownCcnlError,
)
from italian_payroll_engine.surtax.jurisdiction.types import REGION_CODES
from italian_payroll_engine.surtax.loaders import load_surtax_rules


@pytest.mark.parametrize(
    "slug", ["agenzie-viaggio-fiavet", "lavoro-domestico-convivente"]
)
def test_summary_preserves_contract_fields(slug: str) -> None:
    """The summary exposes the validated contract's metadata and validity."""
    contract = load_ccnl(slug)
    meta = contract.meta
    expected = ContractSummary(
        ccnl_id=CcnlId(meta.ccnl_id),
        name=meta.name,
        cnel_code=meta.cnel_code,
        family=meta.family.id,
        readiness=contract.verification.readiness,
        validity=model_window(contract),
        withholding_agent=meta.withholding_agent,
        sources=tuple(meta.sources),
    )
    assert contract_summary(contract) == expected


def test_verify_payload_rejects_bad_hash_and_provenance() -> None:
    """Both integrity checks reject invalid data and identify its file."""
    for payload in (
        {"ruleset": {"source_hash": "incorrect"}},
        {"provenance": {"status": "verified"}},
    ):
        with pytest.raises(DataIntegrityError, match=r"example\.json"):
            _verify_payload(payload, "example.json")


def test_resolve_unknown_suggests_case_insensitive_slug_or_name() -> None:
    """Unknown identifiers retain their spelling and suggest either kind of match."""
    first = get_ccnl("agenzie-viaggio-fiavet")
    second = get_ccnl("turismo-federalberghi")
    for query, expected in (
        ("FIAVET", ("agenzie-viaggio-fiavet",)),
        ("VIAGGIO E TURISMO", ("agenzie-viaggio-fiavet",)),
        ("no-match-xyz", ()),
    ):
        with pytest.raises(UnknownCcnlError) as exc:
            resolve_contract((first, second), query)
        assert exc.value.ccnl_id == query
        assert exc.value.suggestions == expected


def test_resolve_limits_suggestions_to_five() -> None:
    """At most five matching identifiers are suggested in input order."""
    base = get_ccnl("agenzie-viaggio-fiavet")
    candidates = tuple(
        replace(base, ccnl_id=CcnlId(f"sample-{i}"), name="Other") for i in range(6)
    )
    with pytest.raises(UnknownCcnlError) as exc:
        resolve_contract(candidates, "sample")
    assert exc.value.suggestions == tuple(f"sample-{i}" for i in range(5))


def test_resolve_invalid_identifier_has_structured_error() -> None:
    """Resolve validates the identifier with its field and feature."""
    with pytest.raises(InvalidInputError) as exc:
        resolve_contract((), cast("str", None))
    assert exc.value.field == "ccnl_id"
    assert exc.value.feature == "catalog"


def test_unique_code_resolves_its_contract() -> None:
    """A code belonging to exactly one candidate resolves to that candidate."""
    contract = get_ccnl("agenzie-viaggio-fiavet")
    assert resolve_contract((contract,), "H052") == contract


def test_shared_code_reports_identifier_and_all_candidates() -> None:
    """An ambiguous code reports the original code and both matching slugs."""
    first = get_ccnl("agenzie-viaggio-fiavet")
    second = get_ccnl("turismo-federalberghi")
    with pytest.raises(UnknownCcnlError) as exc:
        resolve_contract((first, second), "H052")
    assert exc.value.ccnl_id == "H052"
    assert exc.value.suggestions == ("agenzie-viaggio-fiavet", "turismo-federalberghi")


def test_get_slug_returns_its_summary() -> None:
    """A bundled slug selects its own summary."""
    assert get_ccnl("agenzie-viaggio-fiavet").cnel_code == "H052"


def test_get_slug_does_not_depend_on_the_rest_of_the_catalog(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An unavailable full catalog does not prevent loading an individual slug."""

    def unavailable() -> None:
        msg = "full catalog unavailable"
        raise RuntimeError(msg)

    monkeypatch.setattr("italian_payroll_engine.catalog.loaders._load_all", unavailable)
    assert get_ccnl("agenzie-viaggio-fiavet").ccnl_id == "agenzie-viaggio-fiavet"


def test_get_code_resolves_unique_contract() -> None:
    """A unique CNEL code is resolved through the full catalog."""
    assert get_ccnl("C011").ccnl_id == "metalmeccanico-federmeccanica"


def test_get_invalid_identifier_has_structured_error() -> None:
    """Non-string identifiers identify their field and feature."""
    with pytest.raises(InvalidInputError) as exc:
        get_ccnl(cast("str", None))
    assert exc.value.field == "ccnl_id"
    assert exc.value.feature == "catalog"


def test_search_invalid_query_has_structured_error() -> None:
    """Non-string queries identify their field and feature."""
    with pytest.raises(InvalidInputError) as exc:
        search_ccnls(cast("str", None))
    assert exc.value.field == "query"
    assert exc.value.feature == "catalog"


def test_search_slug_case_insensitively() -> None:
    """A slug-only substring matches regardless of query case."""
    assert [s.ccnl_id for s in search_ccnls("AGENZIE-VIAGGIO-FIAVET")] == [
        "agenzie-viaggio-fiavet"
    ]


def test_search_name_case_insensitively() -> None:
    """A name-only substring finds a contract even if absent from its slug."""
    assert "agenzie-viaggio-fiavet" in [
        s.ccnl_id for s in search_ccnls("VIAGGIO E TURISMO")
    ]
    assert search_ccnls("no-such-query-xyz") == ()


def test_search_combines_family_and_query() -> None:
    """A family restricts the matching contracts."""
    assert [
        s.ccnl_id for s in search_ccnls("artigianato", family="metalmeccanica")
    ] == ["metalmeccanico-artigianato"]


def test_regions_are_available_tables_sorted_by_name() -> None:
    """Regions map the known codes to the year's tables in name order."""
    tables = load_surtax_rules(2026).regionale
    expected = tuple(
        sorted(
            (Jurisdiction(c, n) for c, n in REGION_CODES.items() if n in tables),
            key=lambda j: j.name,
        )
    )
    assert Jurisdiction("IT-25", "Lombardia") in expected
    assert regions(2026) == expected


def test_municipalities_are_year_rows_sorted_by_name() -> None:
    """Every municipal row keeps its Belfiore code and name in name order."""
    rows = load_surtax_rules(2026).comunale
    expected = tuple(
        sorted(
            (Jurisdiction(c, row.nome) for c, row in rows.items()), key=lambda j: j.name
        )
    )
    assert Jurisdiction("A001", "Abano Terme") in expected
    assert municipalities(2026) == expected


def test_a_slug_resolves_its_contract_among_several() -> None:
    """The exact slug picks the second candidate, not the first."""
    first = get_ccnl("agenzie-viaggio-fiavet")
    second = get_ccnl("turismo-federalberghi")
    assert resolve_contract((first, second), "turismo-federalberghi") == second


def test_a_path_to_another_bundled_file_is_not_a_ccnl() -> None:
    """The family catalog sits under the agreements but is not one of them."""
    with pytest.raises(UnknownCcnlError) as exc:
        load_ccnl("family/catalog")
    assert exc.value.ccnl_id == "family/catalog"
