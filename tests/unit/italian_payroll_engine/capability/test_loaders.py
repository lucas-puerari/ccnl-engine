"""Diagnostics for malformed capability catalogs."""

import json

import pytest

from italian_payroll_engine.assurance.models import EvidenceStatus
from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
    parse_capability_catalog,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability,
    CapabilityImplementation,
    CapabilityLayer,
)
from italian_payroll_engine.errors import DataIntegrityError


def test_non_object_reports_actual_type() -> None:
    """The document diagnostic identifies the received type."""
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, [])
    assert str(error.value) == "Capability catalog for 2026: expected object, got list"


def test_schema_diagnostic_reports_actual_version() -> None:
    """The schema diagnostic includes the invalid version."""
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, {"schema_version": 3})
    assert str(error.value) == (
        "Capability catalog for 2026: schema_version must be 2, got 3"
    )


def test_year_diagnostic_reports_actual_year() -> None:
    """The year diagnostic distinguishes the requested and supplied years."""
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, {"schema_version": 2, "year": 2025})
    assert (
        str(error.value) == "Capability catalog for 2026: year must be 2026, got 2025"
    )


def test_capabilities_diagnostic_requires_list() -> None:
    """The catalog identifies a non-list capabilities field."""
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, {"schema_version": 2, "year": 2026})
    assert (
        str(error.value) == "Capability catalog for 2026: 'capabilities' must be a list"
    )


def test_entry_diagnostic_requires_object() -> None:
    """A malformed entry is identified by its position."""
    data = {"schema_version": 2, "year": 2026, "capabilities": [1]}
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, data)
    assert str(error.value) == "Capability catalog for 2026: entry 0 is not an object"


@pytest.mark.parametrize("feature", [None, "", 42])
def test_entry_diagnostic_requires_feature(feature: object) -> None:
    """An entry requires a nonempty string feature."""
    data = {"schema_version": 2, "year": 2026, "capabilities": [{"feature": feature}]}
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, data)
    assert str(error.value) == "Capability catalog for 2026: entry 0 missing 'feature'"


def test_entry_diagnostic_reports_invalid_string_list() -> None:
    """An invalid string list reports the feature and offending value."""
    entry = {
        "feature": "example",
        "layer": "gross",
        "implementation": "native",
        "applies_when": "always",
        "handler": "pipeline",
        "evidence": "derived",
        "variants": [1],
    }
    data = {"schema_version": 2, "year": 2026, "capabilities": [entry]}
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, data)
    assert str(error.value) == (
        "Capability catalog for 2026: entry 0 (example): "
        "expected a list of strings, got [1]"
    )


def test_entry_preserves_declared_fields() -> None:
    """A catalog retains the declared classification, description and facts."""
    entry = {
        "feature": "example",
        "layer": "net",
        "implementation": "native",
        "applies_when": "decided",
        "handler": "decision",
        "evidence": "verified",
        "description": "Example capability",
        "required_facts": ["employee.category", "employee.status"],
        "applicability_facts": ["employee.status"],
    }
    catalog = parse_capability_catalog(
        2026, {"schema_version": 2, "year": 2026, "capabilities": [entry]}
    )
    result = catalog.capabilities[0]
    assert result.layer is CapabilityLayer.NET
    assert result.implementation is CapabilityImplementation.NATIVE
    assert result.applies_when is CapabilityApplicability.DECIDED
    assert result.evidence is EvidenceStatus.VERIFIED
    assert result.description == "Example capability"
    assert result.required_facts == ("employee.category", "employee.status")
    assert result.applicability_facts == ("employee.status",)


def test_entry_defaults_and_unsupported_handler() -> None:
    """Omitted optional fields are empty and unsupported entries have no handler."""
    entry = {
        "feature": "example",
        "layer": "gross",
        "implementation": "unsupported",
        "applies_when": "outside_input",
        "handler": None,
        "evidence": "derived",
    }
    catalog = parse_capability_catalog(
        2026, {"schema_version": 2, "year": 2026, "capabilities": [entry]}
    )
    result = catalog.capabilities[0]
    assert result.handler is None
    assert isinstance(result.description, str)
    assert not result.description
    assert result.required_facts == ()
    assert result.applicability_facts == ()


def test_duplicate_features_diagnostic() -> None:
    """Duplicate features retain the catalog validation diagnostic."""
    entry = {
        "feature": "example",
        "layer": "gross",
        "implementation": "native",
        "applies_when": "always",
        "handler": "pipeline",
        "evidence": "derived",
    }
    data = {"schema_version": 2, "year": 2026, "capabilities": [entry, entry]}
    with pytest.raises(DataIntegrityError) as error:
        parse_capability_catalog(2026, data)
    assert str(error.value) == "capability catalog 2026: duplicate features ['example']"


def test_a_year_the_bundle_does_not_hold_is_not_found() -> None:
    """The missing file is reported with its year and kept as the cause."""
    with pytest.raises(DataIntegrityError) as error:
        load_capability_catalog(1999)
    assert str(error.value) == "Capability catalog for 1999 not found in bundle"
    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_a_file_that_is_not_json_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """The parse error is reported with its year and kept as the cause."""
    monkeypatch.setattr(
        "italian_payroll_engine.capability.loaders.read_resource", lambda _: "{"
    )
    with pytest.raises(DataIntegrityError) as error:
        load_capability_catalog(1998)
    assert str(error.value).startswith(
        "Capability catalog for 1998 is not valid JSON: "
    )
    assert isinstance(error.value.__cause__, json.JSONDecodeError)
