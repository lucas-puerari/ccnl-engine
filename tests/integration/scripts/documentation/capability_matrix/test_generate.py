"""The capability matrix combines the registry with rule provenance."""

from __future__ import annotations

import pytest

from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability,
    CapabilityEntry,
    CapabilityHandler,
    CapabilityImplementation,
    CapabilityLayer,
)
from scripts.documentation.capability_matrix.generate import (
    build_page,
    capability_label,
    capability_rows,
    latest_catalog_year,
)

_IMPL = CapabilityImplementation


def _entry(implementation: CapabilityImplementation) -> CapabilityEntry:
    unsupported = implementation is _IMPL.UNSUPPORTED
    return CapabilityEntry(
        "x",
        CapabilityLayer.NET,
        implementation,
        CapabilityApplicability.OUTSIDE_INPUT
        if unsupported
        else CapabilityApplicability.ALWAYS,
        None if unsupported else CapabilityHandler.PIPELINE,
    )


@pytest.mark.parametrize(
    ("implementation", "counts", "label"),
    [
        (_IMPL.UNSUPPORTED, {"verified": 2}, "non disponibile"),
        (_IMPL.CALLER_SUPPLIED, {"verified": 1}, "fornito dal chiamante"),
        (_IMPL.PARTIAL, {"verified": 2}, "semplificato"),
        (_IMPL.NATIVE, {"derived": 3, "assumed": 1}, "semplificato"),
        (_IMPL.NATIVE, {"missing": 1}, "semplificato"),
        (_IMPL.NATIVE, {"verified": 2}, "verificato"),
        (_IMPL.NATIVE, {"verified": 1, "derived": 1}, "attuato"),
        (_IMPL.NATIVE, {}, "attuato"),
    ],
)
def test_label(
    implementation: CapabilityImplementation, counts: dict[str, int], label: str
) -> None:
    """Unavailable, caller-supplied, simplified, verified, implemented."""
    assert capability_label(_entry(implementation), counts) == label


def test_rows_show_the_registry_and_rule_counts() -> None:
    """A row shows every registry field and the rules by status."""
    catalog = load_capability_catalog(latest_catalog_year())
    counts = {"irpef": {"verified": 0, "derived": 24, "assumed": 0, "missing": 0}}
    rows = capability_rows(catalog, counts)
    (irpef,) = [row for row in rows if row.startswith("| `irpef` ")]
    (exempt,) = [row for row in rows if row.startswith("| `contribution_exemption` ")]
    assert irpef.endswith(
        "| net | native | always | pipeline | nessuno | nessuna | "
        "attuato | 0 / 24 / 0 / 0 |"
    )
    assert "| native | decided | decision | " in exempt
    assert "`employment.contribution_exemption`" in exempt
    assert len(rows) == len(catalog.capabilities) + 2


def test_page_links_to_contract_index() -> None:
    """The page lists capabilities and links to the contract rows."""
    page = build_page(latest_catalog_year())
    assert "## Funzioni { #capabilities }" in page
    assert "[copertura dei CCNL](register/index.md#tabella)" in page
    assert "## CCNL coverage" not in page
    assert "| `base_salary` | Paga base contrattuale | core | gross | native |" in page


def test_matrix_does_not_repeat_contract_rows() -> None:
    """The contract table belongs on the contracts index."""
    page = build_page(latest_catalog_year())
    assert "| # | CCNL | Core | Limits |" not in page
