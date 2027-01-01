"""Overtime paid into the bank: the premium share is paid, the hours rest."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.period.step.input.terms.services import (
    event_hourly_terms,
)
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import _overtime
from tests.unit.italian_payroll_engine.builders import run_context


def test_the_derived_hour_is_decided_at_the_premium_the_bank_pays() -> None:
    """Federmeccanica: half of the 25% premium on 2 hours, the hours banked.

    The multiplier becomes (1.25 - 1) x 0.50 = 0.125, and the decision of the
    derived hour holds the same amount as that of the bank.
    """
    context = run_context("metalmeccanico-federmeccanica", "C3")
    bands = CCNLOvertimeBands.of_run(context)
    event = OvertimeEvent(date(2026, 3, 10), hours=Decimal(2), banked=True)

    resolution = _overtime(event, bands, event_hourly_terms(context))

    paid = resolution.event
    assert isinstance(paid, OvertimeEvent)
    assert paid.multiplier == Decimal("0.125")
    assert paid.hourly_rate is not None
    premium = (paid.hourly_rate * 2 * Decimal("0.125")).quantize(Decimal("0.01"))
    assert [(d.reason_code, d.amount) for d in resolution.decisions] == [
        ("ccnl_hourly_rate_derived", premium),
        ("overtime_bank_premium", premium),
    ]
