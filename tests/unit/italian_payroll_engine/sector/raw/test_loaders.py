"""Tests of raw sector knowledge resource loading."""

from __future__ import annotations

import json
from typing import Any

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.bundle.loaders import Resource
from italian_payroll_engine.errors import DataIntegrityError, UnsupportedTaxYearError
from italian_payroll_engine.sector.raw import loaders


def test_years_filters_dataset_year_and_scope(monkeypatch: pytest.MonkeyPatch) -> None:
    """Only dated terziario entries in the requested dataset count."""
    entries = (
        Resource("a", "sector", 2026, "terziario"),
        Resource("b", "sector", 2025, "other"),
        Resource("c", "sector", None, "terziario"),
        Resource("d", "contribution", 2027, "terziario"),
    )
    monkeypatch.setattr(
        loaders,
        "resources",
        lambda dataset: tuple(r for r in entries if r.dataset == dataset),
    )
    assert loaders._years("sector") == {2026}


@pytest.mark.parametrize(
    ("payload", "reason"),
    [
        ({"ruleset": {"source_hash": "stale"}}, "source_hash mismatch"),
        ({"provenance": {"status": "verified"}}, "provenance labels"),
    ],
)
def test_invalid_resource_identifies_its_filename(
    monkeypatch: pytest.MonkeyPatch, payload: dict[str, Any], reason: str
) -> None:
    """Integrity errors identify the resource for either verification failure."""
    monkeypatch.setattr(loaders, "read_resource", lambda path: json.dumps(payload))
    with pytest.raises(DataIntegrityError) as caught:
        loaders._read_json("sector/2026/terziario.json")
    assert reason in str(caught.value)
    assert "sector/2026/terziario.json" in str(caught.value)


def test_absent_provenance_returns_none() -> None:
    """A data block without provenance has no provenance record."""
    assert loaders._provenance_of({}) is None


@pytest.mark.parametrize(
    "reader", [loaders.read_tax_rules_raw, loaders.read_inps_rules_raw]
)
def test_missing_year_reports_requested_context(reader: object) -> None:
    """A missing sector resource reports its requested year and sector."""
    assert callable(reader)
    with pytest.raises(UnsupportedTaxYearError) as caught:
        reader(1900, TaxSector.TERZIARIO)
    assert caught.value.year == 1900
    assert caught.value.sector == "terziario"
    assert caught.value.supported == loaders.supported_tax_years()
    assert isinstance(caught.value.__cause__, FileNotFoundError)
