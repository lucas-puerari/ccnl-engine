"""Autostrade e trafori, art. 40 c. 1 lett. c: the daily trasferta allowance.

With an overnight stay 30 euro a day; over 12 hours 20 euro, which the first
absorbs: a day of 14 hours is 30.00 with the stay and 20.00 without.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("autostrade-trafori")


@pytest.mark.parametrize(
    ("overnight", "amount"),
    [(True, "30.00"), (False, "20.00")],
    ids=["overnight", "over-12h"],
)
def test_a_day_of_fourteen_hours(overnight: bool, amount: str) -> None:
    """The two allowances are not added."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(14),
        overnight=overnight,
        tfr_base="none",
    )
    plain, away = (
        run(
            "regular",
            3,
            ccnl="autostrade-trafori",
            employment={"level_code": "B1"},
            events=events,
        )
        for events in ((), (event,))
    )
    assert away.period_gross - plain.period_gross == Decimal(amount)
