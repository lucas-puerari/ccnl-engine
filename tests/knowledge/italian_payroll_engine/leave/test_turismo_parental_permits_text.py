"""Art. 111 c. 9, signed 2024 agreement p. 40 (scan, OCR corrected).

"I permessi di cui sopra non maturano per i periodi di assenza del
lavoratore senza diritto alla retribuzione, eccezion fatta per i periodi
di congedo per maternità, per paternità e di congedo parentale."
The signed scan OCR prints "1 permessi" for "I permessi".
Full parental leave April 2026: 104 hours / 12 = 8.666666666666666666666666667
hours of paid permits (the engine's ROL bucket).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_parental_leave_preserves_monthly_paid_permits_accrual() -> None:
    """Parental leave earns the monthly twelfth of paid permits."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = run("regular", 4, events=(leave,))
    accrued = next(
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.ROL
    )

    assert accrued == Decimal(104) / 12
