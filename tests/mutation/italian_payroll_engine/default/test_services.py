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
from functools import cache

from italian_payroll_engine import PayrollEngine, PeriodInput
from italian_payroll_engine.default.services import (
    _defaulted,
    _members,
    _options,
    required_facts,
)
from italian_payroll_engine.inputs import PeriodState
from italian_payroll_engine.results import FactEnforcement, RequiredFact
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    regular_run,
)

_ASSUMED = [
    ("SeniorityFact.birth_date", "assumed"),
    ("EmploymentPeriod.uninterrupted_service_started_on", "assumed"),
    ("SeniorityFact.career_months", "assumed"),
]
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


@cache
def _engine() -> PayrollEngine:
    return PayrollEngine.bundled()


def _facts(request: PeriodInput) -> tuple[RequiredFact, ...]:
    return required_facts(request, _engine().calculate_period(request))


def _listed(request: PeriodInput) -> list[tuple[str, str]]:
    return [(f.field, f.status) for f in _facts(request)]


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


def test_a_run_without_residence_lists_the_assumed_then_the_missing() -> None:
    """Registry order; region and comune are the two facts the run names."""
    facts = replace(RESIDENT_ALGHERO, regione=None, comune_belfiore=None)

    assert _listed(period(commercio_l4(), 1, facts=facts)) == [
        *_ASSUMED,
        ("PeriodFacts.regione", "missing"),
        ("PeriodFacts.comune_belfiore", "missing"),
    ]


def test_each_entry_carries_the_registry_row_and_the_status_of_the_run() -> None:
    """A requirement left open and a pending default, attribute by attribute."""
    facts = replace(RESIDENT_ALGHERO, regione=None, comune_belfiore=None)
    found = {f.field: f for f in _facts(period(commercio_l4(), 1, facts=facts))}
    region = found["PeriodFacts.regione"]
    birth = found["SeniorityFact.birth_date"]

    assert (region.fact, region.capability, region.options) == (
        "facts.regione",
        "addizionale_regionale",
        (),
    )
    assert region.enforcement is FactEnforcement.REQUIREMENT
    assert region.status == "missing"
    assert "regional surtax" in region.consequence
    assert (birth.fact, birth.capability) == ("seniority.birth_date", "seniority")
    assert birth.enforcement is FactEnforcement.PENDING
    assert birth.status == "assumed"


def test_a_stated_pending_fact_is_not_assumed() -> None:
    """The career months are given: only the other two are assumed."""
    employment = commercio_l4()
    assert employment.seniority is not None
    stated = replace(
        employment, seniority=replace(employment.seniority, career_months=0)
    )

    assert _listed(period(stated, 1)) == _ASSUMED[:2]


def test_a_period_asks_only_the_facts_of_a_period_request() -> None:
    """February without history: the year plans' opening states are not asked."""
    assert _listed(period(commercio_l4(), 2)) == [
        ("PeriodInput.opening_state", "missing"),
        *_ASSUMED,
    ]


def test_an_open_category_is_asked_with_its_values() -> None:
    """Concia D2 without category: missing, with the categories to pick from."""
    request = regular_run(
        1,
        employment=replace(CONCIA_D2, category=None),
        opening_state=PeriodState.zero(),
    )
    category = next(f for f in _facts(request) if f.field == "Employment.category")

    assert category.status == "missing"
    assert category.options == _CATEGORIES
