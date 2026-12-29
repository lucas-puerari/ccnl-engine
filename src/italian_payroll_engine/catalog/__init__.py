"""Bundled contracts, ruleset readiness and the capability catalog.

Answers what the engine covers before any run.
"""

from __future__ import annotations

from italian_payroll_engine.agreement.family.models import (
    ContractFamily,
    FamilyAssignment,
)
from italian_payroll_engine.agreement.validity.models import ValidityWindow
from italian_payroll_engine.capability.registry.models import (
    CapabilityCatalog,
    CapabilityEntry,
    CapabilityImplementation,
)
from italian_payroll_engine.catalog.family.services import list_families
from italian_payroll_engine.catalog.level.models import LevelSummary
from italian_payroll_engine.catalog.loaders import (
    CcnlId,
    ContractSummary,
    Jurisdiction,
    get_ccnl,
    municipalities,
    regions,
    search_ccnls,
)
from italian_payroll_engine.provenance.ruleset.assurance.models import (
    AssuranceAxes,
    RulesetAssurance,
    RulesetKind,
)
from italian_payroll_engine.provenance.ruleset.models import (
    RulesetIdentity,
    RulesetReadiness,
)
from italian_payroll_engine.provenance.source.models import SourceDocument
from italian_payroll_engine.sector.raw.loaders import supported_tax_years

__all__ = [
    "AssuranceAxes",
    "CapabilityCatalog",
    "CapabilityEntry",
    "CapabilityImplementation",
    "CcnlId",
    "ContractFamily",
    "ContractSummary",
    "FamilyAssignment",
    "Jurisdiction",
    "LevelSummary",
    "RulesetAssurance",
    "RulesetIdentity",
    "RulesetKind",
    "RulesetReadiness",
    "SourceDocument",
    "ValidityWindow",
    "get_ccnl",
    "list_families",
    "municipalities",
    "regions",
    "search_ccnls",
    "supported_tax_years",
]
