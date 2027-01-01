"""Capability catalog comparison across tax years."""

from italian_payroll_engine.capability.registry.models import (
    CapabilityCatalog,
    CapabilityImplementation,
)
from italian_payroll_engine.capability.results import (
    CapabilityGap,
    CapabilityGapKind,
    CaseFacts,
    compare_with_catalog,
)


def test_wrong_year_gap_identifies_catalog_and_run_year() -> None:
    """A different catalog year produces a catalog-wide wrong-year gap."""
    expected = (
        CapabilityGap(
            "__catalog__",
            CapabilityImplementation.NATIVE,
            "2025",
            CapabilityGapKind.WRONG_YEAR,
        ),
    )
    gaps, scope = compare_with_catalog(
        CapabilityCatalog(2026, ()), {}, CaseFacts(), 2025
    )
    assert gaps == expected
    assert scope == {}
