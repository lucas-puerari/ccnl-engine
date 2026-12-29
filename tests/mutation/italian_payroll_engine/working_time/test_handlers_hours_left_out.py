"""An unpaid absence of a worker paid the hours of the calendar."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month


def test_the_absence_deducts_nothing() -> None:
    """The three hours are not among the 178.33 paid; the decision says it."""
    result = month("B4", 4, AbsenceEvent(date(2026, 4, 8), Decimal(3)))

    assert item(result, "2026-04-regular_evt0") is None
    (told,) = [d for d in result.decisions if d.capability == "absence"]
    assert told.reason_code == "absent_hours_left_out_of_the_hours_paid"
    assert told.status is CalculationStatus.FINAL
    assert told.amount == 0
