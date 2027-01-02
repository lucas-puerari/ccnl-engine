"""The provenance of the rules a run read, and what a missing one does."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.assurance.rule_source.services import (
    MISSING_SOURCE_CODE,
    RuleSource,
    missing_source_issues,
    run_rule_sources,
    weakest_by_capability,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from tests.unit.italian_payroll_engine.builders import run_context

_EVENT = OvertimeEvent(date(2026, 3, 10), Decimal(2))
_RULESET = "ccnl/metalmeccanico-federmeccanica"


def _overtime(status: CalculationStatus) -> CalculationDecision:
    return CalculationDecision(
        capability="overtime",
        status=status,
        reason_code="sample",
        rule="sample",
        rule_version="1",
    )


def test_only_the_rules_of_what_executed_are_returned() -> None:
    """Overtime enters with a final decision, not with an unresolved one."""
    ctx = run_context(events=(_EVENT,))

    def read(*decisions: CalculationDecision) -> list[str]:
        found = run_rule_sources(ctx, decisions, frozenset())
        return [s.rule for s in found if s.capability == "overtime"]

    assert read() == []
    assert read(_overtime(CalculationStatus.INCOMPLETE)) == []
    assert read(_overtime(CalculationStatus.FINAL)) == [
        f"{_RULESET}:work_rules.time_supplements.overtime_bands[OT_DIURNO]",
        f"{_RULESET}:work_rules.time_supplements.hourly_base_method",
    ]


def test_the_core_stages_read_their_rules_without_a_decision() -> None:
    """The level of the CCNL backs the base salary, with its status."""
    sources = run_rule_sources(run_context(), (), frozenset())

    assert sources[0] == RuleSource(
        "base_salary",
        f"{_RULESET}:levels[C3].base_salary[2025-06-01]",
        ProvenanceStatus.VERIFIED,
    )
    assert {"inps_employee", "tfr", "irpef"} <= {s.capability for s in sources}


_SOURCES = (
    RuleSource("irpef", "tax:a", ProvenanceStatus.VERIFIED),
    RuleSource("irpef", "tax:b", ProvenanceStatus.MISSING),
    RuleSource("irpef", "tax:c", ProvenanceStatus.DERIVED),
    RuleSource("tfr", "tax:d", ProvenanceStatus.DERIVED),
)


def test_a_capability_is_as_strong_as_its_weakest_rule() -> None:
    """Missing is below derived and verified, whatever the order."""
    assert weakest_by_capability(_SOURCES) == {
        "irpef": ProvenanceStatus.MISSING,
        "tfr": ProvenanceStatus.DERIVED,
    }


def test_each_rule_without_a_source_makes_the_result_incomplete() -> None:
    """One issue, naming the capability and the rule."""
    (issue,) = missing_source_issues(_SOURCES)

    assert (issue.code, issue.status, issue.cause) == (
        MISSING_SOURCE_CODE,
        CalculationStatus.INCOMPLETE,
        IssueCause.RULE,
    )
    assert issue.message == (
        "irpef: rule tax:b has no source; the amount it feeds cannot be relied upon"
    )
