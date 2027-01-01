"""Unit tests for annual IRPEF trace components and decisions."""

from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.irpef.net.rules import NetIrpef
from italian_payroll_engine.irpef.trace.results import annual_items, somma_esente_items
from italian_payroll_engine.tax_credit.models import SommaEsenteBand, SommaEsenteRules
from italian_payroll_engine.tax_credit.rules import CreditOutcome
from italian_payroll_engine.withholding.rules import PayPeriod
from tests.unit.italian_payroll_engine.builders import make_year_rules


def test_annual_components_and_art15_decision() -> None:
    """The trace preserves each deduction and its statutory identifier."""
    annual = NetIrpef(
        Decimal(5000),
        Decimal(1000),
        Decimal(200),
        None,
        foreign_credit=Decimal(50),
        art15=Decimal(80),
    )
    rules = make_year_rules()
    items, decisions = annual_items(annual, rules, Decimal(25000), Decimal(200), 365)
    assert [(i.name, i.amount, i.rule_id) for i in items] == [
        ("irpef_gross", Decimal(5000), "art11-tuir"),
        ("work_deduction", Decimal(1000), "art13-tuir"),
        ("family_deductions", Decimal(200), "art12-tuir"),
        ("art15_deductions", Decimal(80), "art15-tuir"),
        ("foreign_tax_credit", Decimal(50), "tuir-art165-c1"),
    ]
    assert [i.fonte for i in items[:4]] == [
        "Art. 11 TUIR",
        "Art. 13 co. 1 TUIR",
        "Art. 12 TUIR",
        "Art. 15 TUIR; art. 23 c. 3 DPR 600/1973",
    ]
    assert items[4].fonte
    assert len(decisions) == 1
    decision = decisions[0]
    assert decision.capability == "art15_deductions"
    assert decision.status == CalculationStatus.FINAL
    assert decision.rule == "art15-tuir"
    assert decision.rule_version == str(rules.year)
    assert decision.inputs == {"deduction": "80"}
    assert decision.amount == Decimal(80)


def test_zero_family_deduction_has_no_component() -> None:
    """Zero is not an applicable family deduction."""
    annual = NetIrpef(Decimal(100), Decimal(20), Decimal(0), None)
    items, _ = annual_items(annual, make_year_rules(), Decimal(1000), Decimal(0), 365)
    assert [i.name for i in items] == ["irpef_gross", "work_deduction"]


def test_ulteriore_decision_records_work_days() -> None:
    """The annual trace retains the employment days behind the credit."""
    annual = NetIrpef(
        Decimal(5000),
        Decimal(1000),
        Decimal(0),
        CreditOutcome(Decimal(500), "full_amount"),
    )
    _, decisions = annual_items(
        annual, make_year_rules(), Decimal(25000), Decimal(0), 183
    )
    assert decisions[0].inputs["eligible_work_days"] == "183"


def test_somma_esente_period_share() -> None:
    """Seven percent of 10,000 is 700; a 1,000 period gets 70."""
    schedule = SommaEsenteRules(
        bands=[SommaEsenteBand(up_to=Decimal(20000), rate=Decimal("0.07"))]
    )
    rules = make_year_rules().model_copy(update={"somma_esente": schedule})
    items = somma_esente_items(
        Decimal(10000), rules, 365, period=PayPeriod(regular_taxable=Decimal(1000))
    )
    assert [(i.name, i.amount, i.rule_id) for i in items] == [
        ("somma_esente", Decimal(700), "l207-2024-somma-esente"),
        ("somma_esente_period", Decimal(70), "l207-2024-somma-esente"),
    ]
    assert [i.fonte for i in items] == [
        "Art. 1 c. 4-5 L. 207/2024",
        "Art. 1 c. 7 L. 207/2024; AdE circ. 4/E/2025 par. 1.2",
    ]


@pytest.mark.parametrize(
    ("taxable", "external"),
    [(Decimal(10000), Decimal(10001)), (Decimal(0), Decimal(0))],
)
def test_somma_esente_not_due(taxable: Decimal, external: Decimal) -> None:
    """No trace is emitted above the income limit or for zero income."""
    schedule = SommaEsenteRules(
        bands=[SommaEsenteBand(up_to=Decimal(20000), rate=Decimal("0.07"))]
    )
    rules = make_year_rules().model_copy(update={"somma_esente": schedule})
    assert somma_esente_items(taxable, rules, 365, external) == ()
