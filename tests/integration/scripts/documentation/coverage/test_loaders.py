"""The contracts index shows three axes, coverage from the registry.

A row rates the core payroll path and names the contract's own limits;
what is the same for every contract is listed once, by scope.
"""

from __future__ import annotations

from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from scripts.documentation.coverage.listing import render_contracts_index
from scripts.documentation.coverage.loaders import (
    SCOPES,
    CoverageCells,
    build_coverage_report,
    bundled_ccnls,
    capability_scope,
    coverage_cells,
    latest_catalog_year,
    render_register_index,
)


def test_index_rows_are_the_derived_cells() -> None:
    """Every row prints the cells of the shared derivation, no percentage."""
    year = latest_catalog_year()
    catalog = load_capability_catalog(year)
    report = build_coverage_report(year)
    cells = {c.meta.ccnl_id: coverage_cells(catalog, c) for c in bundled_ccnls()}
    assert {row.ccnl_id: row.cells for row in report.ccnl_rows} == cells
    page = render_register_index(report, year)
    assert "| Base | Limiti | Fonti (v / d / p / m) | Clausole | Verifica |" in page


def test_ccnl_limits_and_sources() -> None:
    """A blocking limitation shows as a limit; sources count the file's rules."""
    year = latest_catalog_year()
    rows = {row.ccnl_id: row for row in build_coverage_report(year).ccnl_rows}
    assert rows["funivie-anef"].cells.limits == "—"
    logistica = rows["logistica-trasporto-confetra"].cells.limits
    assert logistica == "—"
    assert rows["sanita-aran"].cells.limits == ("base_salary")
    assert (
        rows["autoferrotranvieri-internavigatori"].cells.limits == "termination_notice"
    )
    assert rows["lapidei-industria"].cells.limits == "termination_notice"
    assert len(rows["anas"].sources.split(" / ")) == 4


def test_core_is_partial_only_when_the_contract_limits_a_core_capability() -> None:
    """Rows differ by contract: a core limit makes the core path partial."""
    year = latest_catalog_year()
    rows = {row.ccnl_id: row for row in build_coverage_report(year).ccnl_rows}

    assert rows["energia-petrolio-confindustria"].cells.core == "✅"
    assert rows["sanita-aran"].cells.core == "⚠️"
    assert {row.cells.core for row in rows.values()} == {"✅", "⏳", "⚠️"}


def test_a_contract_that_only_waits_for_a_publication_names_the_day() -> None:
    """Complete until then: a gap of today keeps the warning."""
    year = latest_catalog_year()
    rows = {row.ccnl_id: row for row in build_coverage_report(year).ccnl_rows}

    commercio = rows["commercio-confcommercio"].cells
    assert commercio == CoverageCells("⏳", "base_salary (dal 01/10/2027)")
    assert rows["pelli-cuoio-industria-assopellettieri"].cells.core == "⚠️"
    assert rows["multiservizi-anip"].cells == CoverageCells("⚠️", "base_salary")


def test_every_capability_has_one_scope_listed_once() -> None:
    """The page lists each registry capability under exactly one scope."""
    year = latest_catalog_year()
    catalog = load_capability_catalog(year)
    page = render_register_index(build_coverage_report(year), year)

    for entry in catalog.capabilities:
        assert capability_scope(entry) in SCOPES
        assert page.count(f"`{entry.feature}` ({entry.implementation.value})") == 1
    assert {capability_scope(e) for e in catalog.capabilities} <= set(SCOPES)


def test_human_verified_needs_a_human_review_that_records_its_values() -> None:
    """A verified file without such a review is AI verified, never human."""
    year = latest_catalog_year()
    tiers = {
        row.ccnl_id: row.readiness for row in build_coverage_report(year).ccnl_rows
    }
    human = {
        ccnl.meta.ccnl_id
        for ccnl in bundled_ccnls()
        if any(
            review.reviewer_kind == "human" and review.checked
            for review in ccnl.verification.reviews
        )
    }
    assert {i for i, tier in tiers.items() if tier == "human_verified"} <= human
    assert tiers["commercio-confcommercio"] == "ai_verified"
    assert tiers["cooperative-sociali"] != "human_verified"


def test_index_leads_with_the_readiness_split() -> None:
    """The page states the tier counts before the total, from the data."""
    year = latest_catalog_year()
    report = build_coverage_report(year)
    page = render_contracts_index(report)
    human = sum(row.readiness == "human_verified" for row in report.ccnl_rows)
    ai = sum(row.readiness == "ai_verified" for row in report.ccnl_rows)
    draft = sum(row.readiness == "draft" for row in report.ccnl_rows)
    split = page.index(
        f"{len(report.ccnl_rows)} contratti: {human} verificati da una persona,"
        f" {ai} verificati da AI, {draft} in bozza."
    )
    assert split < page.index("| Contratto |")


def test_the_largest_contract_comes_first_with_its_card() -> None:
    """A reader finds the contracts with most workers at the top."""
    page = render_contracts_index(build_coverage_report(latest_catalog_year()))
    rows = [line for line in page.splitlines() if line.startswith("| [")]
    assert (
        "](commercio-confcommercio.md) | H011 | 2.353.179 | marzo&nbsp;2024 |"
        in rows[0]
    )
    assert "](metalmeccanico-federmeccanica.md) | C011 | 1.584.560 |" in rows[1]
    assert "| Contratto | Codice CNEL |" in page
    assert "per nome o per codice CNEL" in page
