"""Art. 127 c. 4, 2010 scan p. 123 (OCR corrected).

"A tutto il personale assente nelle giornate di festività, per riposo
settimanale, per malattia, infortunio, dovrà essere corrisposta una giornata
di retribuzione contrattuale senza alcuna maggiorazione."  Rest day
Saturday, 25 April 2026: 1,660.69 / 26 = 63.87 in addition to the monthly
wage; with the rest on Sunday, the Saturday holiday is a working day that
falls in the monthly pay (c. 3) and pays nothing more.
"""

from decimal import Decimal

import pytest

from ccnl_engine.inputs import Weekday
from tests.knowledge.ccnl_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("rest", "amounts"),
    [(Weekday.SATURDAY, ["63.87"]), (Weekday.SUNDAY, [])],
    ids=["rest-on-the-holiday", "rest-on-another-day"],
)
def test_a_holiday_on_the_weekly_rest_pays_one_day(
    rest: Weekday, amounts: list[str]
) -> None:
    """25 April on the weekly rest day: one unmagnified daily quota."""
    result = run("regular", 4, weekly_rest_day=rest)
    paid = [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]

    assert paid == [Decimal(a) for a in amounts]
