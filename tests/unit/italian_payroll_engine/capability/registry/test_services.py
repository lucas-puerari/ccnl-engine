"""Registry validation and report boundaries."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.capability.loaders import load_capability_catalog
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability,
    CapabilityCatalog,
    CapabilityEntry,
    CapabilityHandler,
    CapabilityImplementation,
)
from italian_payroll_engine.capability.registry.services import (
    _ruled_out,
    capability_report,
    case_facts,
    registry_errors,
    validate_registry,
)
from italian_payroll_engine.capability.requirement.rules import UnresolvedRequirement
from italian_payroll_engine.capability.results import (
    CapabilityGap,
    CapabilityGapKind,
    CapabilityScope,
    CaseFacts,
)
from italian_payroll_engine.capability.trace.models import TraceState
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    DecisionOrigin,
)
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.event.registry.handlers import _HANDLER_REGISTRY
from italian_payroll_engine.events import BonusEvent, OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req
from tests.unit.italian_payroll_engine.builders import run_context

CATALOG = load_capability_catalog(2026)


def test_bundled_registry_has_no_contradictions() -> None:
    """The bundled registry agrees with all registered handlers and facts."""
    assert registry_errors(CATALOG) == []


def test_missing_handler_entry_is_reported() -> None:
    """A handler without an implemented entry is a contradiction."""
    catalog = CapabilityCatalog(
        2026, tuple(e for e in CATALOG.capabilities if e.feature != "irpef")
    )
    assert (
        "irpef: handler registered without an implemented registry entry"
        in registry_errors(catalog)
    )


def test_untraced_entry_is_reported() -> None:
    """An implemented capability must appear in the run trace."""
    ghost = CapabilityEntry(
        "ghost",
        CATALOG.capabilities[0].layer,
        CapabilityImplementation.NATIVE,
        CapabilityApplicability.TERMINATION_RUN,
        CapabilityHandler.PIPELINE,
    )
    catalog = CapabilityCatalog(2026, (*CATALOG.capabilities, ghost))
    assert "ghost: handler not observable in the run trace" in registry_errors(catalog)


class UntracedEvent:
    """Event without a trace mapping."""


def test_untraced_event_handler_is_reported() -> None:
    """An event handler must be observable through an event or decision."""
    handler = next(iter(_HANDLER_REGISTRY.values()))
    with patch.dict(_HANDLER_REGISTRY, {UntracedEvent: handler}):
        errors = registry_errors(CATALOG)
    assert errors == ["UntracedEvent: event handler not observable in the run trace"]


def test_caller_value_declared_native_is_reported() -> None:
    """A capability taking caller values cannot be declared native."""
    entries = tuple(
        replace(e, implementation=CapabilityImplementation.NATIVE)
        if e.feature == "absence"
        else e
        for e in CATALOG.capabilities
    )
    assert (
        "absence: takes caller values in place of a rule but is native"
        in registry_errors(CapabilityCatalog(2026, entries))
    )


def test_caller_supplied_without_values_is_reported() -> None:
    """A caller-supplied entry must actually take caller values."""
    entries = tuple(
        replace(e, implementation=CapabilityImplementation.CALLER_SUPPLIED)
        if e.feature == "welfare"
        else e
        for e in CATALOG.capabilities
    )
    assert (
        "welfare: declared caller_supplied but takes no caller value"
        in registry_errors(CapabilityCatalog(2026, entries))
    )


def test_unknown_applicability_fact_is_reported() -> None:
    """A fact with no request reader cannot drive applicability."""
    entries = tuple(
        replace(
            e,
            required_facts=("facts.residence",),
            applicability_facts=("facts.residence",),
        )
        if e.feature == "addizionale_regionale"
        else e
        for e in CATALOG.capabilities
    )
    assert (
        "addizionale_regionale: applicability fact facts.residence "
        "has no request reader" in registry_errors(CapabilityCatalog(2026, entries))
    )


def test_only_engine_decisions_rule_out_capabilities() -> None:
    """Caller-supplied decisions do not rule out a capability."""
    engine = CalculationDecision(
        "irpef", CalculationStatus.FINAL, "not_applicable", "rule", "2026"
    )
    caller = replace(
        engine, capability="overtime", origin=DecisionOrigin.CALLER_SUPPLIED
    )
    observed = {
        "irpef": TraceState.NOT_APPLICABLE,
        "overtime": TraceState.NOT_APPLICABLE,
    }
    assert _ruled_out((engine, caller), observed) == frozenset({"irpef"})


def test_case_facts_include_closing_regular_run() -> None:
    """The regular run in the final month closes employment."""
    request = replace(
        _req(3), employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31))
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert case_facts(ctx).closes_employment is True


def test_case_facts_keep_only_mapped_event_features() -> None:
    """Overtime declares a feature; a bonus is traced by decision instead."""
    day = date(2026, 3, 10)
    ctx = run_context(
        events=(OvertimeEvent(day, Decimal(1)), BonusEvent(day, Decimal(50)))
    )

    assert case_facts(ctx).event_features == frozenset({"overtime"})


def test_case_facts_distinguish_supplied_and_default_residence_facts() -> None:
    """A stated region leaves only the municipality and family facts unknown."""
    ctx = run_context(regione="IT-62")

    assert case_facts(ctx).absent_facts == frozenset({
        "facts.comune_belfiore",
        "facts.family_composition",
    })


def test_report_records_run_year_and_only_sourced_evidence() -> None:
    """Evidence requirements are selected by sourced capability."""
    entry = next(e for e in CATALOG.capabilities if e.feature == "irpef")
    report = capability_report(
        CATALOG, (), frozenset(), CaseFacts(), 2026, {"irpef": ProvenanceStatus.DERIVED}
    )
    assert report.catalog_year == 2026
    assert report.evidence_required == {"irpef": entry.evidence}
    assert report.rule_sources == {"irpef": ProvenanceStatus.DERIVED}
    assert report.scope["irpef"] is CapabilityScope.APPLICABLE
    assert report.scope["addizionale_regionale"] is CapabilityScope.NOT_APPLICABLE
    assert all(gap.kind is not CapabilityGapKind.WRONG_YEAR for gap in report.gaps)


def test_report_keeps_the_gap_for_an_incomplete_regional_decision() -> None:
    """An applicable regional surtax without a usable table leaves a gap."""
    decision = CalculationDecision(
        "addizionale_regionale",
        CalculationStatus.INCOMPLETE,
        "table_unknown",
        "surtax",
        "2026",
    )

    report = capability_report(CATALOG, (decision,), frozenset(), CaseFacts(), 2026)

    assert report.gaps == (
        CapabilityGap(
            "addizionale_regionale",
            CapabilityImplementation.NATIVE,
            TraceState.UNRESOLVED,
            CapabilityGapKind.UNRESOLVED,
        ),
    )


def test_report_keeps_an_unresolved_applicability_requirement() -> None:
    """No regional decision and no region leave a required fact unresolved."""
    case = CaseFacts(absent_facts=frozenset({"facts.regione"}))

    report = capability_report(CATALOG, (), frozenset(), case, 2026)

    assert report.unresolved == (
        UnresolvedRequirement("addizionale_regionale", "facts.regione"),
    )


def test_report_keeps_the_caller_supplied_rate_field() -> None:
    """An overtime rate supplied in place of a rule remains visible in the report."""
    decision = CalculationDecision(
        "overtime",
        CalculationStatus.FINAL,
        "caller_supplied_rate",
        "overtime",
        "2026",
        origin=DecisionOrigin.CALLER_SUPPLIED,
        inputs={"fields": "hourly_rate"},
    )

    report = capability_report(
        CATALOG,
        (decision,),
        frozenset({"overtime"}),
        CaseFacts(event_features=frozenset({"overtime"})),
        2026,
    )

    assert report.caller_supplied == {"overtime": ("hourly_rate",)}


def test_every_contradiction_of_a_registry_is_raised_together() -> None:
    """The year, then each missing entry."""
    bundled = load_capability_catalog(2026)
    gutted = replace(
        bundled,
        capabilities=tuple(
            e for e in bundled.capabilities if e.feature not in {"irpef", "tfr"}
        ),
    )

    with pytest.raises(DataIntegrityError) as caught:
        validate_registry(gutted)

    message = str(caught.value)
    assert message.startswith("capability catalog 2026: ")
    assert "irpef: handler registered without" in message
    assert "; " in message
    assert "tfr: " in message
