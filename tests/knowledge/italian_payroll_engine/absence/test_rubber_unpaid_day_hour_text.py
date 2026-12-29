"""Signed base Arts. 20 and 50 (PDF pp. 46, 81), unpaid work hours.

Art. 20: "173 / ore lavorative del mese" on the monthly hourly rate, so the
173 cancels. January 2026 has 22 weekdays or 176 hours, holidays included.
At level F: EUR 2,021.12 / 176 = EUR 11.48 for one hour and EUR 91.87
for one ordinary eight-hour day. Art. 50 says an absence is not paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("hours", "amount"), [("1", "11.48"), ("8", "91.87")], ids=["hour", "day"]
)
def test_the_unpaid_hour_and_day(hours: str, amount: str) -> None:
    """The absence is one hour or an ordinary day, with no pay due."""
    event = AbsenceEvent(
        date(2026, 1, 7), Decimal(hours), no_pay_due=True, suspends_accrual=True
    )
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="F",
        year=2026,
        month=1,
        events=(event,),
    )
    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert decision.amount == -Decimal(amount)
