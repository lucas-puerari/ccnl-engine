"""Capability registry model boundaries."""

import pytest

from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability as Applicability,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityCatalog,
    CapabilityEntry,
    CapabilityLayer,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityHandler as Handler,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityImplementation as Implementation,
)


def test_worst_defaults_to_native() -> None:
    """An empty set of implementations is fully native."""
    assert Implementation.worst(()) is Implementation.NATIVE


def test_worst_uses_declared_severity_not_alphabetical_order() -> None:
    """Caller-supplied coverage is worse than native coverage."""
    assert (
        Implementation.worst((Implementation.NATIVE, Implementation.CALLER_SUPPLIED))
        is Implementation.CALLER_SUPPLIED
    )


def test_by_feature_finds_later_entry() -> None:
    """Lookup skips nonmatching entries."""
    first = CapabilityEntry(
        "first",
        CapabilityLayer.GROSS,
        Implementation.NATIVE,
        Applicability.ALWAYS,
        Handler.PIPELINE,
    )
    second = CapabilityEntry(
        "second",
        CapabilityLayer.GROSS,
        Implementation.NATIVE,
        Applicability.ALWAYS,
        Handler.PIPELINE,
    )
    assert CapabilityCatalog(2026, (first, second)).by_feature("second") == second


def test_handler_mismatch_explains_unsupported_rule() -> None:
    """The error identifies the implementation and missing handler."""
    with pytest.raises(
        ValueError,
        match=(
            "an unsupported capability has no handler and every other one has one; "
            "got native with handler None"
        ),
    ):
        CapabilityEntry(
            "pay",
            CapabilityLayer.GROSS,
            Implementation.NATIVE,
            Applicability.ALWAYS,
            None,
        )


def test_applicability_handler_mismatch_explains_expected_handler() -> None:
    """The error identifies the handler required by the predicate."""
    with pytest.raises(
        ValueError,
        match="applies_when event is decided by a event handler, not pipeline",
    ):
        CapabilityEntry(
            "pay",
            CapabilityLayer.GROSS,
            Implementation.NATIVE,
            Applicability.EVENT,
            Handler.PIPELINE,
        )


def test_stray_applicability_fact_is_named() -> None:
    """An applicability fact outside required facts is named in the error."""
    with pytest.raises(ValueError, match=r"got \['missing'\] outside required_facts"):
        CapabilityEntry(
            "pay",
            CapabilityLayer.GROSS,
            Implementation.NATIVE,
            Applicability.DECIDED,
            Handler.DECISION,
            applicability_facts=("missing",),
        )


def test_non_decided_applicability_with_no_stray_facts_says_none() -> None:
    """A predicate mismatch reports that no facts are outside the required set."""
    with pytest.raises(ValueError, match="got none outside required_facts"):
        CapabilityEntry(
            "pay",
            CapabilityLayer.GROSS,
            Implementation.NATIVE,
            Applicability.ALWAYS,
            Handler.PIPELINE,
            required_facts=("fact",),
            applicability_facts=("fact",),
        )


def test_duplicate_features_error_names_year_and_feature() -> None:
    """A duplicate catalog entry is identified in the validation error."""
    entry = CapabilityEntry(
        "pay",
        CapabilityLayer.GROSS,
        Implementation.NATIVE,
        Applicability.ALWAYS,
        Handler.PIPELINE,
    )
    with pytest.raises(
        ValueError, match=r"capability catalog 2026: duplicate features \['pay'\]"
    ):
        CapabilityCatalog(2026, (entry, entry))
