"""The facts a scenario needs, from the engine's facade.

January 2026, Commercio level 4: without region and comune the run names
both as missing; facts the registry still honours by default alone are
listed as assumed.  Every case of the registry whose default adds a
blocker finds the fact it names among the missing ones.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from ccnl_engine import PayrollEngine, PeriodInput
from ccnl_engine.results import FactEnforcement, RequiredFact
from tests.integration.ccnl_engine.default.builders import DEFAULT_CASES
from tests.knowledge.ccnl_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)

_ENGINE = PayrollEngine.bundled()


def _named(facts: tuple[RequiredFact, ...]) -> set[str]:
    return {
        part
        for f in facts
        if f.status == "missing"
        for part in (f.fact, f.fact.rpartition(".")[2], f.field.partition(".")[2])
    }


def test_the_residence_is_missing_and_the_pending_facts_assumed() -> None:
    """No region nor comune: both missing, with their requirement."""
    facts = replace(RESIDENT_ALGHERO, regione=None, comune_belfiore=None)
    found = {
        f.field: f
        for f in _ENGINE.required_facts(period(commercio_l4(), 1, facts=facts))
    }

    assert found["PeriodFacts.regione"].status == "missing"
    assert found["PeriodFacts.regione"].enforcement is FactEnforcement.REQUIREMENT
    assert "regional surtax" in found["PeriodFacts.regione"].consequence
    assert found["PeriodFacts.comune_belfiore"].status == "missing"
    assumed = {f.field for f in found.values() if f.status == "assumed"}
    assert "SeniorityFact.career_months" in assumed
    assert all(
        f.enforcement is FactEnforcement.PENDING
        for f in found.values()
        if f.status == "assumed"
    )


def test_a_stated_residence_is_not_asked() -> None:
    """Alghero stated: no residence fact is missing."""
    found = _ENGINE.required_facts(period(commercio_l4(), 1))
    assert not {f.field for f in found if f.status == "missing"} & {
        "PeriodFacts.regione",
        "PeriodFacts.comune_belfiore",
    }


def test_an_enumeration_lists_its_values() -> None:
    """The category left open: the values to ask for, not one deduced."""
    case = DEFAULT_CASES["Employment.category"][0]
    assert isinstance(case.default, PeriodInput)
    found = {f.field: f for f in _ENGINE.required_facts(case.default)}
    assert {"operaio", "impiegato", "quadro"} <= set(
        found["Employment.category"].options
    )


_NAMING = [
    pytest.param(case, id=f"{field}[{index}]")
    for field, cases in DEFAULT_CASES.items()
    for index, case in enumerate(cases)
    if case.names is not None and isinstance(case.default, PeriodInput)
]


@pytest.mark.parametrize("case", _NAMING)
def test_the_fact_a_default_blocks_on_is_required(case: object) -> None:
    """The fact the default's issue names is among the facts to state.

    Missing when the issue blocks the run, assumed when it is a notice.
    """
    engine = _ENGINE if case.engine is None else case.engine  # type: ignore[attr-defined]
    found = engine.required_facts(case.default)  # type: ignore[attr-defined]
    noticed = {f.fact for f in found if f.enforcement is FactEnforcement.NOTICED}
    assert case.names in _named(found) | noticed  # type: ignore[attr-defined]


def test_a_period_asks_its_own_opening_state_once() -> None:
    """February without January's history: one path, the period's own.

    The same fact of the year plans (``CompetenceYearPlan.opening_state``,
    ``TaxYearPlan.opening_state``) is not a field of a period request.
    """
    request = period(commercio_l4(), 2)
    missing = [
        f.field for f in _ENGINE.required_facts(request) if f.status == "missing"
    ]

    assert missing == ["PeriodInput.opening_state"]


def test_filling_the_path_removes_the_fact() -> None:
    """February opened on January's closing state: nothing is missing any more."""
    january = _ENGINE.calculate_period(period(commercio_l4(), 1))
    request = replace(period(commercio_l4(), 2), opening_state=january.closing_state)

    assert not [f for f in _ENGINE.required_facts(request) if f.status == "missing"]


def test_a_worker_who_declared_nothing_is_asked_nothing() -> None:
    """January without the current-year facts is payable, with notices."""
    request = replace(period(commercio_l4(), 1), current_year=None)
    facts = {f.field: f.status for f in _ENGINE.required_facts(request)}

    assert facts["PeriodInput.current_year"] == "assumed"
    assert facts["InpsBaseYtd.other_employers"] == "assumed"
    assert "missing" not in facts.values()
    assert _ENGINE.calculate_period(request).is_payable
