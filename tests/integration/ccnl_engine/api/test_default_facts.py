"""A default left in a public input is not the fact it stands for.

Concia D2, June 2026, every other fact explicit
(:mod:`tests.knowledge.ccnl_engine.period.builders`) and opened
with the state May closed:
its only blocker is ``rule_source_weak somma_esente``, so the blockers a
field adds or removes are visible.  Two properties of the payability
contract (:mod:`tests.integration.ccnl_engine.api.test_result_payability`): a
default that selects a monetary branch adds a blocker the explicit value
does not have, and the true value of a fact never has more blockers than
the default it replaces, otherwise the false default is the one path that
looks payable.  The residence left unknown is checked by
``test_unknown_residence_is_not_no_surtax`` of the legal scenarios.  The
second property runs on every ``requires_fact`` field of the registry of
input defaults, with one or more request pairs per field
(:mod:`tests.integration.ccnl_engine.default.builders`).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from functools import cache
from typing import Any

import pytest

from ccnl_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    Employment,
    PayrollEngine,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
    TaxYearResult,
)
from ccnl_engine.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
    PeriodState,
)
from ccnl_engine.results import BlockerCode
from tests.integration.ccnl_engine.default.builders import (
    DEFAULT_CASES,
    DefaultCase,
    Request,
)
from tests.integration.ccnl_engine.family.builders import (
    declared_dependent,
)
from tests.knowledge.ccnl_engine.period.builders import (
    CONCIA_D2,
    FACTS,
    competence_year,
    regular_run,
)

_ENGINE = PayrollEngine.bundled()


def _blocker_set(result: PeriodResult) -> set[tuple[BlockerCode, str | None]]:
    return {(b.code, b.feature) for b in result.blockers}


@cache
def _may_closing_state() -> PeriodState:
    """Return the state the May run of the explicit year closes with.

    Returns:
        The closing state of May 2026 of the Concia D2 hired on 1 January.
    """
    year = _ENGINE.calculate_competence_year(competence_year())
    return year.period_results[4].closing_state


def _june_with(
    employment: Employment = CONCIA_D2,
    facts: PeriodFacts = FACTS,
    opening_state: PeriodState | None = None,
) -> PeriodResult:
    """Return the June run opened with the history of its employment.

    ``opening_state`` left ``None`` is that history: the zero state for a
    hire in June, the state May closed otherwise.

    Returns:
        The June 2026 run.
    """
    if opening_state is None:
        period = employment.employment_period
        hired_in_june = period is not None and period.started_on.month == 6
        opening_state = PeriodState.zero() if hired_in_june else _may_closing_state()
    request = regular_run(
        employment=employment, facts=facts, opening_state=opening_state
    )
    return _ENGINE.calculate_period(request)


def _family_blockers(member: Dependent) -> set[tuple[BlockerCode, str | None]]:
    """Return the blockers of the June run with one dependant.

    Returns:
        The code and detail of every blocker of the run.
    """
    composition = FamilyComposition(dependents=(member,))
    result = _june_with(facts=replace(FACTS, family_composition=composition))
    return {(b.code, b.detail) for b in result.blockers}


def _unknown(dependent: Dependent, fact: str) -> Dependent:
    """Return ``dependent`` with the condition ``fact`` left unknown.

    Returns:
        A copy with ``fact`` set to ``None``.
    """
    fields: dict[str, Any] = {fact: None}
    return replace(dependent, **fields)


_ASCENDANT = declared_dependent(DependentRelationship.ASCENDANT)
_SPOUSE = declared_dependent(DependentRelationship.SPOUSE)
_CHILD = declared_dependent(DependentRelationship.CHILD, birth_date=date(2004, 3, 1))
_YOUNG_CHILD = declared_dependent(
    DependentRelationship.CHILD, birth_date=date(2015, 3, 1)
)


class TestDefaultIsNotAFact:
    """A field left to its default must not pass as the fact it stands for."""

    def test_explicit_scenario_is_not_blocked(self) -> None:
        """The premise: with every fact given, nothing blocks the run.

        Every rule it reads cites its source, so a blocker of a variant names
        exactly what the variant changes.
        """
        assert _blocker_set(_june_with()) == set()

    def test_missing_opening_state_mid_year_is_not_a_zero_state(self) -> None:
        """June opened with the zero state adds a missing opening_state.

        The employment is open since 1 January: the withholding of art. 23
        DPR 600/1973 and the INPS massimale of L. 335/1995 art. 2 c. 18 are
        computed on the totals of the year, which the zero state drops.
        """
        default = _june_with(opening_state=PeriodState.zero())

        assert _blocker_set(default) - _blocker_set(_june_with()) == {
            (BlockerCode.MISSING_FACT, None)
        }
        assert {b.detail for b in default.blockers} >= {"opening_state"}
        assert not default.closing_state.history_known

    def test_a_worker_who_declared_nothing_is_payable(self) -> None:
        """January without the current-year facts and the family: notices only.

        The employer takes other income and dependants into account once the
        worker declares them (art. 23 cc. 2 and 4 DPR 600/1973), and the pay
        of other employers once shown (INPS circ. 48/2024).
        """
        stated = regular_run(1, opening_state=PeriodState.zero())
        undeclared = replace(
            stated,
            current_year=None,
            facts=replace(stated.facts, family_composition=None),
        )
        known, assumed = (_ENGINE.calculate_period(r) for r in (stated, undeclared))

        assert set(assumed.blockers) == set(known.blockers)
        assert assumed.period_net == known.period_net
        notices = {i.fact for i in assumed.issues if not i.blocks}
        assert {"other_employers", "current_year", "family_composition"} <= notices

    @pytest.mark.parametrize(
        ("declared", "fact"),
        [
            pytest.param(_ASCENDANT, "cohabiting", id="cohabiting"),
            pytest.param(_SPOUSE, "residency_eligibility", id="residency_eligibility"),
            pytest.param(_SPOUSE, "own_income", id="own_income"),
            pytest.param(_CHILD, "allocation_pct", id="allocation_pct_child"),
            pytest.param(_ASCENDANT, "allocation_pct", id="allocation_pct_ascendant"),
        ],
    )
    def test_undeclared_dependent_condition_is_not_met(
        self, declared: Dependent, fact: str
    ) -> None:
        """A condition of art. 12 TUIR left unknown adds a missing fact.

        Own income (c. 2) and residency (c. 2-bis) condition every deduction
        of c. 1; cohabitation conditions the ascendant one (lett. d); the
        child (lett. c) and ascendant (lett. d) deductions are shared, the
        spouse one (lett. a) is not.
        """
        unknown = _family_blockers(_unknown(declared, fact))
        added = unknown - _family_blockers(declared)

        assert {d for code, d in added if code is BlockerCode.MISSING_FACT} == {fact}

    @pytest.mark.parametrize(
        ("dependent", "fact"),
        [
            pytest.param(_SPOUSE, "cohabiting", id="spouse_cohabiting"),
            pytest.param(_SPOUSE, "allocation_pct", id="spouse_allocation_pct"),
            pytest.param(_CHILD, "cohabiting", id="child_cohabiting"),
            pytest.param(_YOUNG_CHILD, "own_income", id="young_child_own_income"),
            pytest.param(
                replace(_ASCENDANT, cohabiting=False),
                "own_income",
                id="ascendant_not_cohabiting",
            ),
        ],
    )
    def test_condition_that_cannot_grant_a_deduction_adds_nothing(
        self, dependent: Dependent, fact: str
    ) -> None:
        """An unknown condition art. 12 TUIR does not read adds no blocker.

        Cohabitation is read only for an ascendant and the share only for a
        child or an ascendant; a child under 21 all year (lett. c) or an
        ascendant stated not cohabiting (lett. d) gives right to no
        deduction whatever its other conditions.
        """
        unknown = _family_blockers(_unknown(dependent, fact))
        assert unknown == _family_blockers(dependent)

    def test_dependency_interval_has_no_default(self) -> None:
        """The months of art. 12 c. 3 TUIR are never the whole year by default.

        ``None`` states an open end; leaving the interval out is an error.
        """
        with pytest.raises(TypeError, match="dependent_from"):
            Dependent(DependentRelationship.SPOUSE)  # type: ignore[call-arg]


def _blocked(request: Request, engine: PayrollEngine = _ENGINE) -> set[str]:
    """Return what the blockers of ``request`` block.

    Returns:
        The feature of each blocker, its detail when it names no feature.
    """
    return {feature or detail for _, feature, detail in _triples(request, engine)}


def _result(
    request: Request, engine: PayrollEngine = _ENGINE
) -> PeriodResult | CompetenceYearResult | TaxYearResult:
    if isinstance(request, PeriodInput):
        return engine.calculate_period(request)
    if isinstance(request, CompetenceYearPlan):
        return engine.calculate_competence_year(request)
    return engine.calculate_tax_year(request)


def _triples(
    request: Request, engine: PayrollEngine = _ENGINE
) -> set[tuple[BlockerCode, str | None, str]]:
    """Return the blockers of ``request`` through the public facade.

    Returns:
        The code, feature and detail of every blocker of the result.
    """
    found = _result(request, engine).blockers
    return {(b.code, b.feature, b.detail) for b in found}


def _noticed(request: Request, engine: PayrollEngine) -> set[str]:
    """Return the undeclared facts of the worker the notices of a run name.

    Returns:
        Those the run takes as none (``FactEnforcement.NOTICED``).
    """
    result = _result(request, engine)
    runs = (result,) if isinstance(result, PeriodResult) else result.period_results
    undeclared = {"current_year", "family_composition", "other_employers"}
    return undeclared & {i.fact for r in runs for i in r.issues if not i.blocks}


_CASES = [
    pytest.param(case, id=f"{field}[{index}]")
    for field, cases in DEFAULT_CASES.items()
    for index, case in enumerate(cases)
]
_NAMING_CASES = [
    pytest.param(case, id=f"{field}[{index}]")
    for field, cases in DEFAULT_CASES.items()
    for index, case in enumerate(cases)
    if case.names is not None
]


class TestTrueFactHasNoMoreBlockers:
    """Stating a fact never looks less payable than leaving it to its default.

    Otherwise the false default is the one path that looks payable.  Each
    ``requires_fact`` field of the registry of input defaults has a case
    (:mod:`tests.integration.ccnl_engine.default.builders`); a
    field honoured by a blocker or by a notice
    also shows the one its default adds.
    """

    @pytest.mark.parametrize("case", _CASES)
    def test_true_fact_has_no_more_blockers(self, case: DefaultCase) -> None:
        """The run stating the fact blocks no capability the default leaves open.

        Blockers are one per cause, so a stated fact may trade the missing
        fact of a capability for the issue it then meets: the count is not
        the measure, what is blocked is.
        """
        engine = _ENGINE if case.engine is None else case.engine
        assert _blocked(case.true, engine) <= _blocked(case.default, engine)

    @pytest.mark.parametrize("case", _NAMING_CASES)
    def test_default_names_the_fact(self, case: DefaultCase) -> None:
        """The default adds a blocker, or a notice, naming the fact stated."""
        engine = _ENGINE if case.engine is None else case.engine
        added = _triples(case.default, engine) - _triples(case.true, engine)
        noticed = _noticed(case.default, engine) - _noticed(case.true, engine)
        assert case.names in {detail for _, _, detail in added} | noticed
