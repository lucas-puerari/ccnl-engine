"""The employer's INPS rate is stated in the payroll decision."""

from decimal import Decimal

from tests.knowledge.italian_payroll_engine.support import regular_period


def test_terziario_employer_decision_records_the_applied_rate() -> None:
    """2026 terziario INPS: 1783.75 x 0.3011333 rounds to 537.22 EUR.

    The rule's employer rate, not the employee rate, explains this amount.
    """
    result = regular_period()
    (decision,) = (d for d in result.decisions if d.capability == "inps_employer")
    assert decision.rule == "inps/2026/terziario:inps"
    assert decision.inputs["rate"] == Decimal("0.3011333")
    assert decision.amount == Decimal("537.22")
