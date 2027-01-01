"""Check that carried recoveries agree across the payslip, ledger and decision."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.recovery.services import post_carried_recoveries


@pytest.mark.parametrize(
    ("kind", "count", "final", "code", "deduction", "left"),
    [
        ("somma_esente", 10, False, "1704", 12, 72),
        ("trattamento_integrativo", 8, True, None, 75, None),
    ],
)
def test_carried_recovery_keeps_its_origin_and_posting_direction(
    kind: str,
    count: int,
    final: bool,
    code: str | None,
    deduction: int,
    left: int | None,
) -> None:
    """After three payments, €120 leaves €84 in ten slots or €75 in eight."""
    day = date(2026, 2, 27)
    competence = CompetencePeriod(year=2026, month=2)
    context = PolicyContext(2026, day)
    resolver = bundled_policies()
    resolution = resolver.resolve("tax_credit_item", context)
    assert resolution is not None
    plan = RecoveryPlan(kind, Decimal(120), Decimal(15 if final else 12), count, 3)
    result = post_carried_recoveries(
        EmploymentObligations(recoveries=(RecoveryObligation(2025, plan),)),
        2026,
        resolver,
        context,
        competence,
        day,
        "february",
        InstallmentRun(final=final),
    )

    (item,) = result.items
    (entry,) = result.entries
    (decision,) = result.decisions
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(-deduction))
    assert (entry.account, entry.amount) == (
        AccountKind.CREDIT_RECOVERIES,
        Decimal(deduction),
    )
    assert (entry.policy_decision_id, entry.remittance_code) == (
        resolution.policy_id,
        code,
    )
    assert item.item_id == entry.pay_item_id == f"{kind}_recovery_2025_february"
    assert entry.pay_item_kind == "tax_credit_item"
    assert (decision.status, decision.rule_version, decision.amount) == (
        CalculationStatus.FINAL,
        "2025",
        Decimal(-deduction),
    )
    assert decision.inputs == {
        "origin_tax_year": "2025",
        "installment_number": Decimal(4),
        "installments_total": Decimal(count),
        "residual_before": Decimal(75 if final else 84),
    }
    if left is None:
        assert not result.remaining
    else:
        (remaining,) = result.remaining
        assert (remaining.tax_year, remaining.plan.residual) == (2025, Decimal(left))
