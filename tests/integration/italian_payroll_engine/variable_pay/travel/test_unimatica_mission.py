"""Hand oracle: the trasferta and night work of the Unimatica Confapi.

Art. 47 (agreement of 9 July 2018, PDF p. 73): 30% of the daily pay for
each day; after the first month 20%, after the second 10%; 10% when travel
is habitual to the job.  The 50, 35 and 20% struck in the scan are the text
before.  The day is the one of the ferie (art. 69), a fifth of 39 hours over 169.
Level 5, March 2026: 2,065.18 x 7.8 / 169 = 95.316 a day, so 28.59; 19.06 after a
month; 9.53 after two or when habitual.
Art. 36 (renewal of 9 March 2021, from 1 January 2022): ordinary night
work 55% on 2,065.18 over 169 (art. 105) = 12.22 an hour: 8 hours 53.77.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.inputs import NightShiftEvent
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

_DAY = date(2026, 3, 10)
_LEVEL = ("informatica-pmi-unimatica", "5")


@pytest.mark.census("informatica-pmi-unimatica")
@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "28.59"),
        ({"mission_over_month": True}, "19.06"),
        ({"mission_over_month": True, "mission_over_two_months": True}, "9.53"),
        ({"habitual_travel": True}, "9.53"),
        ({"habitual_travel": True, "mission_over_month": True}, "9.53"),
    ],
    ids=["first-month", "second-month", "third-month", "habitual", "largest"],
)
def test_the_share_of_the_daily_pay_falls_with_the_length_of_the_mission(
    changes: dict[str, bool], daily: str
) -> None:
    """The largest discount that applies lowers the 30% once."""
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **changes,  # type: ignore[arg-type]
    )
    result = _run(event, ccnl=_LEVEL)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal(daily)
    expected = {k: "true" for k, v in changes.items() if k.startswith("mission") and v}
    assert {
        k: v for k, v in decision.inputs.items() if k.startswith("mission_over")
    } == expected


@pytest.mark.census("informatica-pmi-unimatica")
def test_ordinary_night_hours_add_fifty_five_percent() -> None:
    """The hours sit in the monthly pay: the band adds the 55% alone."""
    result = _run(NightShiftEvent(_DAY, hours=Decimal(8)), ccnl=_LEVEL)
    (decision,) = (d for d in result.decisions if d.capability == "night_work")
    assert decision.amount == Decimal("53.77")
