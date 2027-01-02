"""Nursing rest distinguishes unpriced hours from statutory paid hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rest.handlers import _handle_nursing_rest
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import LeaveHours, NursingRestEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


@pytest.mark.parametrize("missing", ["daily", "hourly"])
def test_unpriced_nursing_rest_does_not_change_pay(missing: str) -> None:
    """Report the missing basis and block rather than deducting unpriced hours."""
    event = NursingRestEvent(
        (LeaveHours(date(2026, 3, 2), Decimal(2)),), date(2025, 10, 1)
    )
    ctx = event_context(_req(3), daily_quota=missing != "daily")
    if missing == "hourly":
        ctx = replace(ctx, hourly=HourlyTerms())
    effect = _handle_nursing_rest(event, ctx)
    assert not effect.items
    (issue,) = effect.issues
    assert (issue.capability, issue.status, issue.blocks) == (
        "nursing_rests",
        CalculationStatus.INCOMPLETE,
        True,
    )
    if missing == "daily":
        assert issue.code == "insured_absence_without_daily_quota"
        assert not effect.decisions
    else:
        assert issue.code == "nursing_rest_hours_underived"
        (decision,) = effect.decisions
        assert (decision.status, decision.reason_code, decision.amount) == (
            CalculationStatus.INCOMPLETE,
            issue.code,
            Decimal(0),
        )


def test_priced_nursing_rest_replaces_employer_pay_with_inps_indemnity() -> None:
    """Two March C3 hours cost €2,158.26 / 173 * 2 = €24.95, repaid in full."""
    event = NursingRestEvent(
        (LeaveHours(date(2026, 3, 2), Decimal(2)),), date(2025, 10, 1)
    )
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    expected = Decimal("24.95")

    effect = _handle_nursing_rest(event, ctx)

    assert [
        (line.source_item_id, line.pay_item_kind, line.account, line.amount)
        for line in effect.intents
    ] == [
        ("evt0_abs", "absence_deduction", AccountKind.EMPLOYEE_DEDUCTIONS, expected),
        ("evt0_inps", "maternity_item", AccountKind.CASH_EARNINGS, expected),
    ]
    (decision,) = effect.decisions
    assert (decision.status, decision.amount) == (CalculationStatus.FINAL, expected)
    assert effect.cover is DayCover.INSURER
    assert effect.issues == []
