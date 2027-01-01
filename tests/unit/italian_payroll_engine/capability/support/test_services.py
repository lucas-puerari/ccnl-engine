"""Coverage is derived independently for each registry capability."""

from dataclasses import replace

import pytest

from italian_payroll_engine.agreement.facade import CCNL, CoverageNote, NoteKind
from italian_payroll_engine.capability.loaders import load_capability_catalog
from italian_payroll_engine.capability.registry.models import (
    CapabilityCatalog,
    CapabilityImplementation,
    CapabilityLayer,
)
from italian_payroll_engine.capability.support.services import (
    CcnlCapability,
    ccnl_capabilities,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.limitation.models import MonetaryImpact, NoteLimitation


def _contract(*notes: CoverageNote) -> CCNL:
    ccnl = load_ccnl("logistica-trasporto-confetra")
    return ccnl.model_copy(
        update={"coverage": ccnl.coverage.model_copy(update={"notes": notes})}
    )


def _catalog(implementation: CapabilityImplementation) -> CapabilityCatalog:
    entry = load_capability_catalog(2026).capabilities[0]
    return CapabilityCatalog(
        2026,
        (
            replace(
                entry,
                feature="example",
                layer=CapabilityLayer.GROSS,
                implementation=implementation,
                handler=None
                if implementation is CapabilityImplementation.UNSUPPORTED
                else entry.handler,
            ),
        ),
    )


@pytest.mark.parametrize("implementation", list(CapabilityImplementation))
def test_unnamed_capability_preserves_registry_implementation(
    implementation: CapabilityImplementation,
) -> None:
    """An unmentioned entry retains its implementation, layer and name."""
    expected = (
        CcnlCapability("example", CapabilityLayer.GROSS, implementation, False),
    )
    assert ccnl_capabilities(_catalog(implementation), _contract()) == expected


@pytest.mark.parametrize(
    ("implementation", "expected"),
    [
        (CapabilityImplementation.NATIVE, CapabilityImplementation.PARTIAL),
        (CapabilityImplementation.CALLER_SUPPLIED, CapabilityImplementation.PARTIAL),
        (CapabilityImplementation.PARTIAL, CapabilityImplementation.PARTIAL),
        (CapabilityImplementation.UNSUPPORTED, CapabilityImplementation.UNSUPPORTED),
    ],
)
def test_missing_note_limits_named_capability(
    implementation: CapabilityImplementation, expected: CapabilityImplementation
) -> None:
    """Missing data lowers native and caller-supplied entries, not unsupported ones."""
    note = CoverageNote(
        kind=NoteKind.MISSING, text="Missing data", capability="example"
    )
    rows = (CcnlCapability("example", CapabilityLayer.GROSS, expected, True),)
    assert ccnl_capabilities(_catalog(implementation), _contract(note)) == rows


def test_informational_note_does_not_limit_capability() -> None:
    """A named informational note is not a missing-data declaration."""
    note = CoverageNote(kind=NoteKind.INFO, text="Information", capability="example")
    expected = (
        CcnlCapability(
            "example", CapabilityLayer.GROSS, CapabilityImplementation.NATIVE, False
        ),
    )
    assert (
        ccnl_capabilities(_catalog(CapabilityImplementation.NATIVE), _contract(note))
        == expected
    )


def test_blocking_limitation_alone_limits_capability() -> None:
    """A monetary simplification limits coverage without a missing note."""
    note = CoverageNote(
        kind=NoteKind.SIMPLIFICATION,
        text="Simplified calculation",
        capability="example",
        monetary_impact=MonetaryImpact.YES,
        limitation=NoteLimitation(variant="simplified", remediation="Add the rule"),
    )
    expected = (
        CcnlCapability(
            "example", CapabilityLayer.GROSS, CapabilityImplementation.PARTIAL, True
        ),
    )
    assert (
        ccnl_capabilities(_catalog(CapabilityImplementation.NATIVE), _contract(note))
        == expected
    )


def test_unknown_missing_capability_is_rejected() -> None:
    """A missing capability absent from the registry is identified in the error."""
    note = CoverageNote(kind=NoteKind.MISSING, text="Missing", capability="unknown")
    with pytest.raises(DataIntegrityError, match="unknown"):
        ccnl_capabilities(_catalog(CapabilityImplementation.NATIVE), _contract(note))
