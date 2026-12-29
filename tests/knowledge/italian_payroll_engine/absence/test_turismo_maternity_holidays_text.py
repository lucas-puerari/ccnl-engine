"""Art. 127 c. 5 with art. 179, 2010 text pp. 123 and 153 (OCR corrected).

Art. 127 c. 5: "Per le festività cadenti nel periodo di assenza
obbligatoria per gravidanza e puerperio la lavoratrice ha diritto ad una
indennità integrativa di quella a carico dell'INPS da corrispondersi a
carico del datore di lavoro."  The clause states no measure; art. 179 sets
the integration of every day of the five months "in modo da raggiungere
complessivamente la misura del cento per cento della retribuzione
giornaliera netta", holidays included.  So no second top-up: a holiday of the
leave is one of its calendar days.

April 2026, level 4, leave from 1 March: Easter Monday (6 April) and 25
April fall in it.  INPS 0.80 x (1660.69 / 30 + 1660.69 x 2 / 360) x 30
= 1549.98, which stands for 1549.98 / (1 - 0.0975667) = 1717.56 of gross
pay, above the 1660.69 of the month: no integration and no holiday item.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_the_leave_holidays_are_covered_by_the_daily_integration() -> None:
    """The INPS share covers the holidays with the other days; nothing on top."""
    result = run(
        "regular", 4, events=(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31)),)
    )
    items = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id
    }

    assert items == {"abs": Decimal("1660.69"), "inps": Decimal("1549.98")}
