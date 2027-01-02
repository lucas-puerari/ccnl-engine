"""Turismo Confesercenti arts. 394(2) and 395, travel agencies (PDF pp. 257-258).

"Al personale che presta la propria opera nelle festività di cui all'art. 134
è dovuta oltre alla normale retribuzione anche quella per le ore di servizio
effettivamente prestate, con la maggiorazione del quaranta per cento."  Level
4 of the imprese di viaggio table (art. 159, PDF p. 116), June 2026:
1,640.69 / 172 x 8 = 76.31 for the hours and 40% of it, 30.52: 106.83, each
item rounded on its own.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("turismo-confesercenti")
def test_eight_holiday_hours_in_a_travel_agency() -> None:
    """The hours and their 40% on top of the monthly pay."""
    holiday = HolidayWorkEvent(
        date(2026, 6, 2), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
    )

    result = regular_period(
        ccnl_id="turismo-confesercenti",
        level_code="4",
        month=6,
        events=(holiday,),
        employer=EmployerProfile(headcount=Headcount(5), subsector="agenzie_viaggio"),
    )

    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert sorted(items) == [Decimal("30.52"), Decimal("76.31")]
    assert sum(items) == Decimal("106.83")
