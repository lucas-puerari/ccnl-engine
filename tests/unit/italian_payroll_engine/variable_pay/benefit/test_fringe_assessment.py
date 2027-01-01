"""Annual fringe thresholds, their provenance, and whole assessment records."""

from decimal import Decimal

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.variable_pay.benefit.handlers import (
    FringeAssessment,
    fringe_threshold_of,
)
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

_RULES = load_variable_pay_rules(2026).fringe_benefit
_SOURCE = _RULES.provenance.location if _RULES.provenance else None


def test_threshold_selects_child_limit_and_preserves_statutory_source() -> None:
    """L. 207/2024 art. 1 c. 390: 2026 has EUR 1,000 or EUR 2,000 with a child."""
    for child, amount in [(False, Decimal(1000)), (True, Decimal(2000))]:
        assert fringe_threshold_of(_RULES, 2026, with_children=child) == (
            FringeThreshold(
                amount=amount,
                with_children=child,
                higher=Decimal(2000),
                tax_year=2026,
                rule="tax/variable-pay-rules/2026",
                rule_version="2026.1",
                source=_SOURCE,
            )
        )
    assert _SOURCE is not None
    assert _SOURCE.section == "art. 1 cc. 390-391"


def test_threshold_without_ruleset_keeps_year_and_missing_family_fact() -> None:
    """In 2026 EUR 1,500 needs the child's status: the fallback year is 2026."""
    rules = _RULES.model_copy(update={"ruleset": None, "provenance": None})
    assert fringe_threshold_of(
        rules, 2026, with_children=None, missing_fact="own_income"
    ) == FringeThreshold(
        amount=Decimal(1000),
        with_children=None,
        higher=Decimal(2000),
        missing_fact="own_income",
        tax_year=2026,
        rule="fringe_benefit",
        rule_version="2026",
        source=None,
    )


def test_crossing_limit_taxes_only_yet_untaxed_yearly_value() -> None:
    """AdE 4/E/2025 par. 2.7: 900 + 300 = 1,200; 100 taxed earlier leaves 1,100."""
    threshold = fringe_threshold_of(_RULES, 2026, with_children=False)
    assessment = FringeAssessment(threshold, Decimal(300), Decimal(900), Decimal(100))
    assert assessment.ytd_total == Decimal(1200)
    assert assessment.taxable == Decimal(1100)
    assert assessment.retroactive == Decimal(800)
    assert assessment.issue() is None
    assert assessment.decision() == CalculationDecision(
        capability="fringe_benefit",
        status=CalculationStatus.FINAL,
        reason_code="above_threshold_retroactive",
        rule="tax/variable-pay-rules/2026",
        rule_version="2026.1",
        inputs={
            "tax_year": "2026",
            "threshold_annual": Decimal(1000),
            "dependent_children": "false",
            "amount": Decimal(300),
            "ytd_before": Decimal(900),
            "ytd_total": Decimal(1200),
            "taxed_before": Decimal(100),
            "retroactive_amount": Decimal(800),
        },
        source=_SOURCE,
        amount=Decimal(1100),
    )


def test_unknown_family_gives_provisional_full_year_and_missing_fact() -> None:
    """L. 207/2024 art. 1 c. 390: EUR 1,500 exceeds 1,000 but not 2,000."""
    threshold = fringe_threshold_of(
        _RULES, 2026, with_children=None, missing_fact="own_income"
    )
    assessment = FringeAssessment(threshold, Decimal(1500), Decimal(0), Decimal(0))
    assert assessment.decision() == CalculationDecision(
        capability="fringe_benefit",
        status=CalculationStatus.PROVISIONAL,
        reason_code="above_threshold",
        rule="tax/variable-pay-rules/2026",
        rule_version="2026.1",
        inputs={
            "tax_year": "2026",
            "threshold_annual": Decimal(1000),
            "dependent_children": "unknown",
            "amount": Decimal(1500),
            "ytd_before": Decimal(0),
            "ytd_total": Decimal(1500),
            "taxed_before": Decimal(0),
            "retroactive_amount": Decimal(0),
        },
        source=_SOURCE,
        amount=Decimal(1500),
    )
    assert assessment.issue() == CalculationIssue(
        code="fringe_threshold_undetermined",
        capability="fringe_benefit",
        message=(
            "the fringe-benefit threshold depends on whether a child is "
            "within the own-income limit of art. 12 c. 2 TUIR (L. "
            "207/2024 art. 1 c. 390): state the family composition and "
            "the own income of each child; the standard threshold is "
            "applied meanwhile"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="own_income",
        cause=IssueCause.CONDITION,
    )


def test_exact_threshold_is_exempt_even_when_earlier_value_was_taxed() -> None:
    """Art. 51 c. 3 TUIR: EUR 900 + 100 = 1,000, so no additional taxable."""
    threshold = fringe_threshold_of(_RULES, 2026, with_children=False)
    assessment = FringeAssessment(threshold, Decimal(100), Decimal(900), Decimal(50))
    assert assessment.taxable == 0
    assert assessment.issue() is None
    decision = assessment.decision()
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "within_threshold"
    assert decision.amount == 0
    assert decision.inputs["retroactive_amount"] == 0


def test_child_limit_keeps_1500_exempt() -> None:
    """L. 207/2024 art. 1 c. 390: a declared child raises 1,000 to 2,000."""
    threshold = fringe_threshold_of(_RULES, 2026, with_children=True)
    assessment = FringeAssessment(threshold, Decimal(600), Decimal(900), Decimal(0))
    decision = assessment.decision()
    assert decision.amount == 0
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs["dependent_children"] == "true"
    assert decision.inputs["threshold_annual"] == Decimal(2000)
    assert assessment.issue() is None
