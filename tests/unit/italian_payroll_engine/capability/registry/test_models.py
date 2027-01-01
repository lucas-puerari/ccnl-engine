"""Capability registry entries: implementation, handler and applicability."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from italian_payroll_engine.assurance.models import EvidenceStatus
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability,
    CapabilityCatalog,
    CapabilityEntry,
    CapabilityHandler,
    CapabilityImplementation,
    CapabilityLayer,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability as Applicability,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityHandler as Handler,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityImplementation as Implementation,
)

_NATIVE = CapabilityImplementation.NATIVE
_UNSUPPORTED = CapabilityImplementation.UNSUPPORTED


def entry(
    feature: str = "irpef",
    implementation: CapabilityImplementation = _NATIVE,
    applies_when: CapabilityApplicability = CapabilityApplicability.ALWAYS,
    handler: CapabilityHandler | None = CapabilityHandler.PIPELINE,
) -> CapabilityEntry:
    """Return a registry entry of the net layer.

    Returns:
        The entry.
    """
    return CapabilityEntry(
        feature, CapabilityLayer.NET, implementation, applies_when, handler
    )


class TestImplementation:
    """Implementations are ordered from native to unsupported."""

    def test_worst(self) -> None:
        """The worst of several implementations is the last in order."""
        partial = CapabilityImplementation.PARTIAL
        assert CapabilityImplementation.worst((_NATIVE, partial)) is partial
        assert CapabilityImplementation.worst(list(CapabilityImplementation)) is (
            _UNSUPPORTED
        )

    def test_worst_of_nothing_is_native(self) -> None:
        """An empty layer has nothing missing."""
        assert CapabilityImplementation.worst(()) is _NATIVE


class TestEntry:
    """An entry is consistent with its handler and its predicate."""

    def test_defaults(self) -> None:
        """Evidence defaults to derived; text fields to empty."""
        native = entry()
        assert native.evidence is EvidenceStatus.DERIVED
        assert not native.description
        assert native.variants == ()
        assert native.required_facts == ()

    def test_frozen(self) -> None:
        """Assigning to a field raises FrozenInstanceError."""
        with pytest.raises(FrozenInstanceError):
            entry().feature = "g"  # type: ignore[misc]

    def test_unsupported_without_handler(self) -> None:
        """An unsupported capability has no handler."""
        unsupported = entry(
            "inail", _UNSUPPORTED, CapabilityApplicability.OUTSIDE_INPUT, None
        )
        assert unsupported.handler is None

    def test_unsupported_with_handler_is_rejected(self) -> None:
        """A handler would claim a decision the engine does not take."""
        with pytest.raises(ValueError, match="unsupported capability has no handler"):
            entry("inail", _UNSUPPORTED)

    def test_implemented_without_handler_is_rejected(self) -> None:
        """A computed capability needs a handler that decides it."""
        with pytest.raises(ValueError, match="every other one has one"):
            entry(handler=None)

    @pytest.mark.parametrize(
        ("applies_when", "handler"),
        [
            (CapabilityApplicability.ALWAYS, CapabilityHandler.DECISION),
            (CapabilityApplicability.DECIDED, CapabilityHandler.EVENT),
            (CapabilityApplicability.EVENT, CapabilityHandler.PIPELINE),
        ],
    )
    def test_predicate_needs_its_handler(
        self, applies_when: CapabilityApplicability, handler: CapabilityHandler
    ) -> None:
        """The predicate reads the trace of the handler kind it names."""
        with pytest.raises(ValueError, match="is decided by"):
            entry(applies_when=applies_when, handler=handler)

    def test_termination_predicate_takes_any_handler(self) -> None:
        """A run fact does not depend on the handler kind."""
        closing = entry(
            applies_when=CapabilityApplicability.TERMINATION_RUN,
            handler=CapabilityHandler.EVENT,
        )
        assert closing.handler is CapabilityHandler.EVENT


class TestApplicabilityFacts:
    """Applicability facts are required facts of a decided capability."""

    @staticmethod
    def _decided(required: tuple[str, ...], gating: tuple[str, ...]) -> CapabilityEntry:
        return CapabilityEntry(
            "addizionale_regionale",
            CapabilityLayer.NET,
            _NATIVE,
            CapabilityApplicability.DECIDED,
            CapabilityHandler.DECISION,
            required_facts=required,
            applicability_facts=gating,
        )

    def test_a_required_fact_of_a_decided_capability_gates_it(self) -> None:
        """The residence decides whether the regional surtax applies."""
        surtax = self._decided(("facts.regione",), ("facts.regione",))
        assert surtax.applicability_facts == ("facts.regione",)
        assert entry().applicability_facts == ()

    def test_a_fact_the_capability_does_not_read_is_rejected(self) -> None:
        """An applicability fact is one of the facts the capability reads."""
        with pytest.raises(ValueError, match=r"\['facts.comune_belfiore'\]"):
            self._decided(("facts.regione",), ("facts.comune_belfiore",))

    def test_a_capability_that_is_not_decided_is_rejected(self) -> None:
        """Only a decision can leave a capability not applicable."""
        with pytest.raises(ValueError, match="applies_when always"):
            CapabilityEntry(
                "irpef",
                CapabilityLayer.NET,
                _NATIVE,
                CapabilityApplicability.ALWAYS,
                CapabilityHandler.PIPELINE,
                required_facts=("facts.regione",),
                applicability_facts=("facts.regione",),
            )


class TestCatalog:
    """The catalog holds one entry per feature."""

    def test_by_feature(self) -> None:
        """Lookup by feature returns the entry or None."""
        catalog = CapabilityCatalog(2026, (entry(),))
        assert catalog.by_feature("irpef") == entry()
        assert catalog.by_feature("unknown") is None

    def test_duplicate_features_are_rejected(self) -> None:
        """Two entries for one feature would contradict each other."""
        with pytest.raises(ValueError, match=r"duplicate features \['irpef'\]"):
            CapabilityCatalog(2026, (entry(), entry()))

    def test_implemented_leaves_out_unsupported(self) -> None:
        """Only the capabilities the engine computes need a handler."""
        unsupported = entry(
            "inail", _UNSUPPORTED, CapabilityApplicability.OUTSIDE_INPUT, None
        )
        catalog = CapabilityCatalog(2026, (entry(), unsupported))
        assert catalog.implemented() == (entry(),)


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
