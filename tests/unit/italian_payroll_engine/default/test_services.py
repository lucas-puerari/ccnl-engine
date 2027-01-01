"""Tests for the facts a scenario needs: missing, assumed or not asked.

The runs are January 2026 of the Commercio 4th-level impiegato: its
pending registry fields left to their default, on a capability the run
decides, are ``SeniorityFact.birth_date`` (seniority), and
``EmploymentPeriod.uninterrupted_service_started_on`` and
``SeniorityFact.career_months`` (base salary).  The other pending fields
are stated, belong to no instance of the request, or feed ``leave``,
which an event-free run does not decide.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.default.models import FactEnforcement
from italian_payroll_engine.default.services import (
    _defaulted,
    _members,
    _options,
    required_facts,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder

_CATEGORIES = ("operaio", "impiegato", "quadro", "dirigente")


@dataclass(frozen=True)
class _Leaf:
    name: str


@dataclass(frozen=True)
class _Tree:
    last: object
    shared: object
    again: object
    nothing: object
    group: object
    kind: object


def test_every_dataclass_instance_is_walked_once_depth_first() -> None:
    """The last member is walked first; repeats, values and classes are not."""
    shared, first, grouped = _Leaf("shared"), _Leaf("first"), _Leaf("grouped")
    tree = _Tree(
        last=first,
        shared=shared,
        again=shared,
        nothing=None,
        group=(grouped, "text"),
        kind=_Leaf,
    )

    assert list(_members(tree)) == [tree, grouped, shared, first]


def test_a_field_left_to_its_default_is_defaulted_and_a_stated_one_is_not() -> None:
    """``career_months`` of the seniority, ``None`` by default."""
    request = period(commercio_l4(), 1)
    seniority = request.employment.seniority
    assert seniority is not None
    stated = replace(
        request,
        employment=replace(
            request.employment, seniority=replace(seniority, career_months=0)
        ),
    )

    assert _defaulted(request, "SeniorityFact", "career_months")
    assert not _defaulted(stated, "SeniorityFact", "career_months")
    assert not _defaulted(request, "Dependent", "own_income")


def test_a_default_built_by_a_factory_is_recognised() -> None:
    """``EmployerProfile.options`` is an empty mapping made for each instance."""
    request = period(commercio_l4(), 1)

    assert _defaulted(request, "EmployerProfile", "options")


def test_the_options_of_a_field_are_the_values_of_its_enumeration() -> None:
    """The category is one of the four of art. 2095 of the civil code."""
    request = period(commercio_l4(), 1)

    assert _options(request, "Employment", "category") == _CATEGORIES


def test_a_field_without_enumeration_or_not_held_has_no_options() -> None:
    """A value type, an unknown field and an absent owner offer no values."""
    request = period(commercio_l4(), 1)

    assert _options(request, "Employment", "weekly_hours") == ()
    assert _options(request, "Employment", "no_such_field") == ()
    assert _options(request, "Dependent", "own_income") == ()


def test_required_facts_reports_missing_and_decided_defaults_in_registry_order() -> (
    None
):
    """Only a period field is actionable, and a pending default alone is assumed."""
    employment = commercio_l4()
    assert employment.seniority is not None
    request = period(
        replace(
            employment,
            category=None,
            seniority=replace(employment.seniority, career_months=0),
        ),
        2,
    )
    opening = CalculationIssue(
        "opening_state_unknown",
        "The February opening state is unstated.",
        CalculationStatus.INCOMPLETE,
        fact="opening_state",
    )
    category = CalculationIssue(
        "worker_category_unknown",
        "The worker category is unstated.",
        CalculationStatus.INCOMPLETE,
        fact="category",
    )
    result = replace(
        ResultBuilder().build(),
        issues=(opening, category),
        decisions=tuple(
            CalculationDecision(
                capability=capability,
                status=CalculationStatus.FINAL,
                reason_code="applied",
                rule="ccnl/commercio-confcommercio",
                rule_version="2026",
            )
            for capability in ("seniority", "base_salary")
        ),
    )
    found = required_facts(request, result)
    assert [(row.field, row.status, row.capability) for row in found] == [
        ("PeriodInput.opening_state", "missing", "irpef"),
        ("Employment.category", "missing", "worker_category"),
        ("SeniorityFact.birth_date", "assumed", "seniority"),
        ("EmploymentPeriod.uninterrupted_service_started_on", "assumed", "base_salary"),
    ]
    first, worker, birth, _ = found
    assert first.fact == "opening_state"
    assert first.enforcement is FactEnforcement.REPORTED
    assert "later run" in first.consequence
    assert worker.fact == "employment.category"
    assert worker.options == _CATEGORIES
    assert birth.enforcement is FactEnforcement.PENDING
    assert birth.fact == "seniority.birth_date"
    assert birth.options == ()
