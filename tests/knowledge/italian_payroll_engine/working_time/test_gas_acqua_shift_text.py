"""Gas-Acqua art. 24 c. 10 (CCNL 2025, PDF p. 97).

"Per ogni ora di effettivo lavoro in giorno feriale, escluso l'orario
notturno: 5,5%" of the hourly pay of the shift worker.  Level 3, July 2026:
2,191.09 / 167 x 5.5% x 8 = 5.77.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("gas-acqua-utilitalia")
def test_eight_hours_of_a_weekday_day_shift() -> None:
    """The supplement alone."""
    shift = ShiftWorkEvent(date(2026, 7, 10), hours=Decimal(8), kind=ShiftKind.DAY)

    result = regular_period(
        ccnl_id="gas-acqua-utilitalia", level_code="3", month=7, events=(shift,)
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal("5.77")
