"""Unit tests for the family deductions of one run: decision, inputs, issues."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.family.loaders import load_family_deduction_rules
from italian_payroll_engine.family.services import (
    REQUIRED_FACT_MISSING,
    RunFamily,
    resolve_family,
)
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)

_D = Decimal
_RULES = load_family_deduction_rules(2026)
_SPOUSE = DependentRelationship.SPOUSE
_CHILD = DependentRelationship.CHILD
_DAY = date(2026, 3, 1)


def _facts(tax_year: int = 2026) -> CurrentYearTaxFacts:
    """Return facts with 6,000 of external income (5,000 + 1,500 - 500).

    Returns:
        The facts of the tax year, declared on 1 March 2026.
    """
    return CurrentYearTaxFacts(
        tax_year=tax_year,
        other_employment_income=_D(5000),
        other_employment_inps_base=_D(5500),
        other_income=_D(1500),
        main_dwelling_income=_D(500),
        exempt_regime_income=_D(0),
        estimated_on=_DAY,
        quality=IncomeEstimateQuality.DECLARED,
    )


def _spouse_only() -> FamilyComposition:
    """Return a family with a spouse, every condition stated.

    Returns:
        The family composition.
    """
    return FamilyComposition(dependents=(declared_dependent(relationship=_SPOUSE),))


def test_final_decision_amount_is_the_total_deduction() -> None:
    """Spouse at 30,000 of reddito: 710 (art. 12 c. 1 lett. a), stated facts."""
    run = RunFamily(_spouse_only(), _RULES, _facts(), _D(24000), conguaglio=False)
    decision = run.decision()
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "deductions_applied"
    assert decision.amount == _D(710)


def test_no_deduction_due_above_every_ceiling_is_final_zero() -> None:
    """Spouse at 200,000 of reddito: above the ceiling, nothing is due."""
    run = RunFamily(_spouse_only(), _RULES, _facts(), _D(190000), conguaglio=False)
    decision = run.decision()
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "no_deduction_due"
    assert decision.amount == _D(0)


def test_decision_inputs_carry_the_income_and_the_facts() -> None:
    """Reddito 30,000 + 6,000 external = 36,000; facts of 1 March 2026 stated."""
    run = RunFamily(_spouse_only(), _RULES, _facts(), _D(30000), conguaglio=False)
    inputs = run.decision().inputs
    assert inputs["own_income"] == _D(30000)
    assert inputs["reddito_complessivo"] == _D(36000)
    assert inputs["external_income"] == _D(6000)
    assert inputs["estimated_on"] == "2026-03-01"
    assert inputs["estimate_quality"] == "declared"
    assert inputs["months"] == "spouse:12"


def test_decision_inputs_name_the_months_of_each_dependent() -> None:
    """A spouse and a child, both due in all twelve months."""
    family = FamilyComposition(
        dependents=(
            declared_dependent(relationship=_SPOUSE),
            declared_dependent(relationship=_CHILD, birth_date=date(2001, 3, 1)),
        )
    )
    run = RunFamily(family, _RULES, _facts(), _D(30000), conguaglio=False)
    assert run.decision().inputs["months"] == "spouse:12,child:12"


def test_undetermined_income_is_named_and_simulated() -> None:
    """Without facts the reddito is undetermined; the simulation is kept."""
    run = RunFamily(_spouse_only(), _RULES, None, _D(30000), conguaglio=False)
    decision = run.decision()
    assert decision.status is CalculationStatus.PROVISIONAL
    assert decision.reason_code == REQUIRED_FACT_MISSING
    assert decision.amount is None
    assert decision.inputs["reddito_complessivo"] == "undetermined"
    assert decision.inputs["simulated_amount"] == _D(710)
    assert decision.inputs["external_income"] == "none"
    assert decision.inputs["estimated_on"] == "none"
    assert decision.inputs["estimate_quality"] == "none"


def test_income_issue_names_facts_of_another_year() -> None:
    """Facts of 2025 are not used in 2026: the issue says which facts were found."""
    run = RunFamily(_spouse_only(), _RULES, _facts(2025), _D(30000), conguaglio=False)
    issues = run.issues()
    assert len(issues) == 1
    issue = issues[0]
    assert issue.code == "family_income_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "current_year"
    assert "current-year facts of 2025" in issue.message


def test_income_issue_says_no_facts_when_none_are_supplied() -> None:
    """No facts at all: the issue says so."""
    run = RunFamily(_spouse_only(), _RULES, None, _D(30000), conguaglio=False)
    (issue,) = run.issues()
    assert "no current-year facts" in issue.message


def test_decision_rule_is_the_ruleset_of_the_rules_when_stated() -> None:
    """The rules of 2026 carry their ruleset: its id and version are the rule."""
    ruleset = _RULES.ruleset
    assert ruleset is not None
    run = RunFamily(_spouse_only(), _RULES, _facts(), _D(24000), conguaglio=False)
    decision = run.decision()
    assert decision.rule == ruleset.id
    assert decision.rule_version == ruleset.version


def test_decision_rule_falls_back_to_the_tax_year_without_ruleset() -> None:
    """No ruleset: the rule is the tax-year family deductions, version the year."""
    rules = _RULES.model_copy(update={"ruleset": None})
    run = RunFamily(_spouse_only(), rules, _facts(), _D(24000), conguaglio=False)
    decision = run.decision()
    assert decision.rule == "tax/2026/family-deductions"
    assert decision.rule_version == "2026"


def _unknown_spouse_run() -> RunFamily:
    """Return a run with both spouse conditions unknown.

    Returns:
        The run with known external income.
    """
    spouse = Dependent(_SPOUSE, dependent_from=None, dependent_until=None)
    return RunFamily(
        FamilyComposition(dependents=(spouse,)),
        _RULES,
        _facts(),
        _D(24000),
        conguaglio=False,
    )


def test_decision_inputs_list_each_unknown_condition() -> None:
    """Unknown income and residency are listed in order, comma-separated."""
    inputs = _unknown_spouse_run().decision().inputs
    assert inputs["missing_facts"] == "own_income,residency_eligibility"


def test_unknown_condition_issue_identifies_the_condition() -> None:
    """Each unknown condition produces an incomplete family issue."""
    issues = _unknown_spouse_run().issues()
    assert tuple(issue.fact for issue in issues) == (
        "own_income",
        "residency_eligibility",
    )
    for issue in issues:
        assert issue.code == "dependent_condition_unknown"
        assert issue.capability == "family_deductions"
        assert issue.status is CalculationStatus.INCOMPLETE


def test_unknown_condition_issue_explains_the_deduction() -> None:
    """The issue explains that an unknown condition excludes the deduction."""
    issue = _unknown_spouse_run().issues()[0]
    assert "dependant takes no deduction" in issue.message


def test_unknown_condition_issue_gives_complete_explanation() -> None:
    """The issue identifies the unknown condition and its deduction consequence."""
    issue = _unknown_spouse_run().issues()[0]
    assert issue.message == (
        "a dependant may give right to an art. 12 TUIR deduction and "
        "leaves Dependent.own_income unknown: state it; until then the "
        "dependant takes no deduction"
    )


def test_resolve_family_without_rules_computes_nothing() -> None:
    """Family and rules are both needed: either missing gives no run."""
    assert resolve_family(_spouse_only(), None, None, _D(0), conguaglio=False) is None
    assert resolve_family(None, _RULES, None, _D(0), conguaglio=False) is None
