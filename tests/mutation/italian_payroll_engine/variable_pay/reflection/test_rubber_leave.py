"""The signed shift average is paid only on actual ferie days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.variable_pay.test_rubber_shift_average_text import (  # noqa: E501
    run,
)


def test_ferie_bucket_and_quantity_control_the_average() -> None:
    """EUR 100 / 21.625 per ferie day, or / 173 per hour of ROL."""
    month = PayrollRun.regular(2026, 6)
    day = date(2026, 6, 15)
    for bucket, quantity, difference in (
        (LeaveBucket.FERIE, "5", "23.12"),
        (LeaveBucket.FERIE, "1", "4.62"),
        (LeaveBucket.ROL, "5", "2.89"),
    ):
        event = LeaveTakenEvent(day, bucket, Decimal(quantity))
        paid = run(month, Decimal(100), event).period_gross
        plain = run(month, Decimal(0), event).period_gross
        assert (paid - plain).quantize(Decimal("0.01")) == Decimal(difference)
