"""Nursing rest distinguishes unpriced hours from statutory paid hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rest.handlers import _handle_nursing_rest
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import LeaveHours, NursingRestEvent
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
