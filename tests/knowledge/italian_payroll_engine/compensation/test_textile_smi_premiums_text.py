"""SMI arts. 36, 38 and 39, signed 2022 PDF pp. 56, 58-59.

Level 3 in March 2026 is EUR 1853.17 (signed renewal PDF p. 37).
The ordinary hour is 1853.17 / 173. Two night-holiday overtime hours
cost 2 x 1.66 ordinary hours, EUR 35.56. Two ordinary night-holiday
hours cost 2 x 1.54 ordinary hours, EUR 32.99. Two Sunday hours
with rest another day earn 2 x 38% ordinary hours, EUR 8.14.
Eight shift hours earn 8 x 1.38% ordinary hours, EUR 1.18.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(
            OvertimeEvent(
                date(2026, 3, 10), Decimal(2), kind=OvertimeKind.NIGHT_HOLIDAY
            ),
            Decimal("35.56"),
            id="overtime-night-holiday-66",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 3, 19), hours=Decimal(2), kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            Decimal("32.99"),
            id="ordinary-night-holiday-54",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 3, 8), hours=Decimal(2), kind=HolidayWorkKind.SUNDAY
            ),
            Decimal("8.14"),
            id="ordinary-sunday-38",
        ),
        pytest.param(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY),
            Decimal("1.18"),
            id="ordinary-shift-1-point-38",
        ),
    ],
)
def test_the_premium_has_its_own_tier(
    event: OvertimeEvent | HolidayWorkEvent | ShiftWorkEvent, amount: Decimal
) -> None:
    """The signed rates are 66%, 54%, 38% and 1.38%, respectively."""
    result = regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(event,)
    )
    assert (
        sum(
            (item.amount for item in result.pay_items if "_evt0" in item.item_id),
            Decimal(0),
        )
        == amount
    )
