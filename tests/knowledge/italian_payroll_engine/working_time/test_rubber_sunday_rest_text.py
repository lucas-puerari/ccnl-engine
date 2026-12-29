"""Signed base Art. 12 c. 4 n. 4 and c. 9, PDF pp. 37-39.

At level I (EUR 1,614.73, January 2026), eight ordinary Sunday
hours with Tuesday as the weekly rest day pay only the 25% premium:
1,614.73 / 173 * 8 * .25 = EUR 18.67 after rounding. An ordinary
rotating day shift adds 4%, EUR 2.99, for EUR 21.66 total.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_ordinary_sunday_with_a_different_weekly_rest() -> None:
    """The monthly pay already covers the ordinary hours, so only 25% is added."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        events=(
            HolidayWorkEvent(
                date(2026, 1, 4), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
            ),
        ),
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I"},
    )
    amounts = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert amounts == [Decimal("18.67")]
    assert (Decimal("1614.73") / 173 * 8 * Decimal("0.25")).quantize(
        Decimal("0.01")
    ) == Decimal("18.67")


def test_sunday_shift_premiums_are_additive() -> None:
    """Art. 12 c. 9: rotating day shift 4% plus Sunday 25%.

    Art. 19 c. 1 alone is the base (c. 8): 1,614.73 / 173 x 8 x 29% = 21.65,
    21.66 with each premium rounded.  An adult: c. 10 is for minors.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        events=(
            HolidayWorkEvent(
                date(2026, 1, 4), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
            ),
            ShiftWorkEvent(date(2026, 1, 4), hours=Decimal(8), kind=ShiftKind.DAY),
        ),
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I", "roles": frozenset()},
    )
    amounts = [i.amount for i in result.pay_items if "_evt" in i.item_id]
    assert sum(amounts, Decimal(0)) == Decimal("21.66")


def test_a_rotating_night_shift_on_a_sunday_with_compensatory_rest() -> None:
    """28% + EUR 10.38 + 25%: 74.67 x 28% = 20.91, 74.67 x 25% = 18.67; 49.96."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        events=(
            HolidayWorkEvent(
                date(2026, 1, 4), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
            ),
            ShiftWorkEvent(
                date(2026, 1, 4), hours=Decimal(8), kind=ShiftKind.NIGHT, shifts=1
            ),
        ),
        weekly_rest_day=Weekday.TUESDAY,
        employment={"level_code": "I", "roles": frozenset()},
    )
    amounts = [i.amount for i in result.pay_items if "_evt" in i.item_id]
    assert sum(amounts, Decimal(0)) == Decimal("49.96")
