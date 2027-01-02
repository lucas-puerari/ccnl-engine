"""Chimica art. 9 H: the amount in cifra of the night shift.

Renewal of 15 April 2025 (p. 47): the amount for eight hours of night shift,
13.50 since the renewal of 2018, is 15.50 from 1 July 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("month", "amount"), [(6, "13.50"), (7, "15.50")], ids=["june", "july"]
)
def test_the_night_shift_amount_of_2027(month: int, amount: str) -> None:
    """Eight night hours on shifts, before and from the step."""
    day = date(2027, month, 10)
    result = commercio_run(
        ShiftWorkEvent(day, hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=1),
        run=PayrollRun.regular(2027, month),
        payment_date=date(2027, month, 27),
        ccnl_id="chimica-farmaceutica-federchimica",
        level_code="D1",
    )

    (paid,) = (
        d.amount
        for d in result.decisions
        if d.inputs.get("band_code") == "CHIM_TURNO_NOTTURNO_CIFRA"
        and d.reason_code == "ccnl_supplement_applied"
    )
    assert paid == Decimal(amount)
