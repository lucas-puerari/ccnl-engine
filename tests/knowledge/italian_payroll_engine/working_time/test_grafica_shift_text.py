"""Grafica editoria art. 27, shift workers (CCNL 2021, PDF p. 56).

"Ai lavoratori turnisti sarà corrisposta la maggiorazione del 6% per il 1° e
2° turno sul salario o stipendio contrattuale (valore base e indennità di
contingenza)."  Level D2, March 2026: 1,543.15 / 173 x 6% x 8 = 4.28.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("grafica-editoria-aieg")
def test_eight_hours_of_the_first_or_second_shift() -> None:
    """The supplement alone."""
    shift = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY)

    result = regular_period(
        ccnl_id="grafica-editoria-aieg", level_code="D2", month=3, events=(shift,)
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal("4.28")
