"""Art. 128 c. 4, 2010 scan p. 124 (scan, OCR corrected).

"Al lavoratore assente nella stessa giornata per riposo settimanale dovrà
essere corrisposta una giornata di retribuzione contrattuale senza alcuna
maggiorazione." Rest day Wednesday, 4 November 2026: 1,695.69 / 26
= EUR 65.22, rounded, in addition to the monthly wage.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_fourth_november_on_weekly_rest_pays_one_day() -> None:
    """The fourth of November on weekly rest pays one unmagnified daily quota."""
    result = run("regular", 11, weekly_rest_day=Weekday.WEDNESDAY)
    (item,) = [i for i in result.pay_items if i.item_id.startswith("sunday_holiday_")]

    assert item.amount == Decimal("65.22")
