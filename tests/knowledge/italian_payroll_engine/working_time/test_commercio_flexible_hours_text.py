"""Commercio Confcommercio art. 143, the banked hours not recovered.

"In caso di mancata fruizione dei riposi compensativi individuali di cui agli
artt. 141 e 142, le ore di maggior lavoro prestate e contabilizzate nella
banca delle ore saranno liquidate con la maggiorazione prevista per le ore di
straordinario corrispondente entro e non oltre il 31 dicembre dell'anno
successivo a quello di maturazione" (2026 text, PDF p. 177); art. 140 (PDF p.
175) pays alike the hours not recovered at the end of its programme.

The employer states the hours left as overtime of a weekday in the month that
pays them.  Level IV at 1,823.00: 8 hours x 1,823.00 / 168 x 1.15 (art. 152,
the 41st to the 48th hour) = 99.83.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("commercio-confcommercio")
def test_the_hours_left_are_paid_with_the_overtime_premium() -> None:
    """Eight hours at 15%: 99.83."""
    hours = OvertimeEvent(date(2026, 3, 31), Decimal(8), kind=OvertimeKind.WEEKDAY)
    result = commercio_run(hours)

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("99.83")
    ]
