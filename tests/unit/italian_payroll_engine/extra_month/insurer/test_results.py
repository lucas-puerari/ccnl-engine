"""The insurer deduction and its effect on event totals."""

from decimal import Decimal

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.extra_month.insurer.results import (
    WithheldRatei,
    withholding,
)
from tests.unit.italian_payroll_engine.severance.builders import settlement_context


def test_withholding_records_the_deduction_and_sickness_decision() -> None:
    """The sick-day treatment includes INPS and IRPEF but not TFR."""
    ctx = settlement_context()
    result = withholding(ctx, "insurer", Decimal(12), "insurer share", "clause")

    (item,) = result.items
    (decision,) = result.decisions
    assert item.quantity == Decimal(1)
    assert item.source == "insurer share"
    assert decision.capability == "sickness"
    assert decision.rule_version == "2026"
    assert (result.inps, result.tfr, result.irpef) == (
        Decimal(12),
        Decimal(0),
        Decimal(12),
    )


def test_added_to_subtracts_each_base_and_appends_evidence() -> None:
    """Each base loses its own amount and existing evidence is retained."""
    decision = withholding(
        settlement_context(), "insurer", Decimal(1), "share", "clause"
    ).decisions[0]
    issue = CalculationIssue(
        code="notice",
        message="Notice",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )
    totals = _EventTotals(
        inps_base=Decimal(100),
        tfr_base=Decimal(80),
        irpef_base=Decimal(70),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
        decisions=(decision,),
        issues=(issue,),
    )
    withheld = WithheldRatei(
        inps=Decimal(10),
        tfr=Decimal(20),
        irpef=Decimal(30),
        decisions=(decision,),
        issues=(issue,),
    )

    result = withheld.added_to(totals)

    assert (result.inps_base, result.tfr_base, result.irpef_base) == (
        Decimal(90),
        Decimal(60),
        Decimal(40),
    )
    assert result.decisions == (decision, decision)
    assert result.issues == (issue, issue)
