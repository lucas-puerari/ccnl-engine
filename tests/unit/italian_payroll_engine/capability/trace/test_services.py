"""Trace states and caller-supplied field boundaries."""

from italian_payroll_engine.capability.trace.models import TraceState
from italian_payroll_engine.capability.trace.services import (
    build_traces,
    caller_supplied_fields,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    DecisionOrigin,
)
from italian_payroll_engine.pension_fund.rules import NOT_ENROLLED
from italian_payroll_engine.period.decision.override.services import (
    CALLER_DECLARED_AMOUNT,
)
from italian_payroll_engine.withholding.agent.rules import NOT_WITHHOLDING_AGENT


def test_event_trace_keeps_its_feature_name() -> None:
    """An event handler with an effect traces its own feature."""
    traces = {
        trace.feature: trace.state
        for trace in build_traces((), frozenset({"fringe_benefit"}))
    }
    assert traces["fringe_benefit"] == TraceState.COMPUTED


def test_event_decision_takes_precedence_over_execution() -> None:
    """An event decision determines the state even when its handler ran."""
    decision = CalculationDecision(
        "fringe_benefit", CalculationStatus.INCOMPLETE, "missing", "rule", "2026"
    )
    traces = {
        trace.feature: trace.state
        for trace in build_traces((decision,), frozenset({"fringe_benefit"}))
    }
    assert traces["fringe_benefit"] == TraceState.UNRESOLVED


def test_applied_decision_overrides_not_applicable_reason() -> None:
    """A capability with an applied rule is not wholly ruled out."""
    decisions = (
        CalculationDecision(
            "pension_fund_contribution",
            CalculationStatus.FINAL,
            NOT_ENROLLED,
            "rule",
            "2026",
        ),
        CalculationDecision(
            "pension_fund_contribution",
            CalculationStatus.FINAL,
            "applied",
            "rule",
            "2026",
        ),
    )
    traces = {
        trace.feature: trace.state for trace in build_traces(decisions, frozenset())
    }
    assert traces["pension_fund_contribution"] == TraceState.COMPUTED


def test_worst_decision_survives_a_later_final_decision() -> None:
    """A later final decision cannot improve an incomplete capability."""
    decisions = (
        CalculationDecision(
            "seniority", CalculationStatus.INCOMPLETE, "missing", "rule", "2026"
        ),
        CalculationDecision(
            "seniority", CalculationStatus.FINAL, "applied", "rule", "2026"
        ),
    )
    traces = {
        trace.feature: trace.state for trace in build_traces(decisions, frozenset())
    }
    assert traces["seniority"] == TraceState.UNRESOLVED


def test_caller_fields_are_comma_separated() -> None:
    """Each comma-separated field is reported in sorted order."""
    decision = CalculationDecision(
        "overtime",
        CalculationStatus.FINAL,
        "caller_rule",
        "rule",
        "2026",
        inputs={"fields": "rate,hours"},
        origin=DecisionOrigin.CALLER_SUPPLIED,
    )
    declared_amount = CalculationDecision(
        "company_supplement",
        CalculationStatus.FINAL,
        CALLER_DECLARED_AMOUNT,
        "request",
        "2026",
        inputs={"fields": "amount"},
        origin=DecisionOrigin.CALLER_SUPPLIED,
    )
    calculated = CalculationDecision(
        "seniority", CalculationStatus.FINAL, "applied", "rule", "2026"
    )
    assert caller_supplied_fields((decision, declared_amount, calculated)) == {
        "overtime": ("hours", "rate")
    }


def test_missing_caller_fields_produces_empty_tuple() -> None:
    """A caller decision without a fields input has no named fields."""
    decision = CalculationDecision(
        "overtime",
        CalculationStatus.FINAL,
        "caller_rule",
        "rule",
        "2026",
        origin=DecisionOrigin.CALLER_SUPPLIED,
    )
    assert caller_supplied_fields((decision,)) == {"overtime": ()}


def test_a_supplied_rate_does_not_make_an_unexecuted_feature_computed() -> None:
    """The caller's overtime decision records a rate, not execution of the handler."""
    decision = CalculationDecision(
        "overtime",
        CalculationStatus.FINAL,
        "caller_supplied_rate",
        "request:events[0].OvertimeEvent",
        "request",
        inputs={"fields": "hourly_rate"},
        origin=DecisionOrigin.CALLER_SUPPLIED,
    )
    seniority = CalculationDecision(
        "seniority", CalculationStatus.FINAL, "applied", "rule", "2026"
    )
    for executed, expected in (
        (frozenset(), TraceState.SKIPPED),
        (frozenset({"overtime"}), TraceState.COMPUTED),
    ):
        traces = build_traces((decision, seniority), executed)
        (trace,) = [t for t in traces if t.feature == "overtime"]
        assert trace.state is expected
        assert {t.feature: t.state for t in traces}["seniority"] is TraceState.COMPUTED


def test_core_irpef_trace_is_not_applicable_without_a_withholding_agent() -> None:
    """The core IRPEF stage traces the employer's lack of withholding duty."""
    decision = CalculationDecision(
        "irpef", CalculationStatus.FINAL, NOT_WITHHOLDING_AGENT, "rule", "2026"
    )
    traces = {t.feature: t.state for t in build_traces((decision,), frozenset())}
    assert traces["irpef"] is TraceState.NOT_APPLICABLE


def test_capability_without_a_catalog_default_keeps_its_decision_state() -> None:
    """A provisional decision for an unlisted capability still produces a trace."""
    decision = CalculationDecision(
        "other_substitute_tax", CalculationStatus.PROVISIONAL, "applied", "rule", "2026"
    )
    traces = {t.feature: t.state for t in build_traces((decision,), frozenset())}
    assert traces["other_substitute_tax"] is TraceState.PARTIAL
