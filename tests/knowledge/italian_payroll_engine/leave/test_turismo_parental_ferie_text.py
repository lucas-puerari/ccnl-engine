"""Art. 130 c. 9, signed 2024 agreement p. 41 (scan, OCR corrected).

"Ai fini del diritto alle ferie, dal computo dell'anzianità di servizio
non vanno detratti gli eventuali periodi di assenza per maternità,
paternità e congedo parentale, nonché per malattia o infortunio."
The crossed-out words "limitatamente al periodo di assenza obbligatoria"
are NOT part of the amended text. Full parental leave in April 2026:
26 ferie days / 12 = 2.166666666666666666666666667 accrued days.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_parental_leave_preserves_monthly_ferie_accrual() -> None:
    """Parental leave does not reduce the month's ferie seniority."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = run("regular", 4, events=(leave,))
    accrued = next(
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )

    assert accrued == Decimal(26) / 12
