"""Hand oracle: the trasferta bands of Allevatori AIA and Agenti immobiliari.

AIA art. 25: EUR 18 (abroad 36) for each 24 hours or fraction over 12
hours, half for a fraction over 6 and up to 12.  FIAIP art. 131 p. 4: EUR
13 for a mission over 8 and up to 24 hours, 26 over 24, 10% less past a
month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)


def _daily(ccnl_id: str, **fields: object) -> object:
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        tfr_base="none",
        **fields,  # type: ignore[arg-type]
    )
    level = load_ccnl(ccnl_id).levels[-1].code
    result = _run(event, ccnl=(ccnl_id, level))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("organizzazioni-allevatori-aia")
@pytest.mark.parametrize(
    ("hours", "abroad", "daily"),
    [
        ("6", False, "0"),
        ("10", False, "9.00"),
        ("13", False, "18.00"),
        ("13", True, "36.00"),
    ],
)
def test_aia_pays_the_fraction_of_the_day(hours: str, abroad: bool, daily: str) -> None:
    """Half over 6 hours, whole over 12, twice abroad."""
    paid = _daily(
        "organizzazioni-allevatori-aia", hours_away=Decimal(hours), abroad=abroad
    )
    assert paid == Decimal(daily)


@pytest.mark.census("agenti-immobiliari-fiaip")
@pytest.mark.parametrize(
    ("hours", "over_month", "daily"),
    [
        ("7", False, "0"),
        ("20", False, "13.00"),
        ("30", False, "26.00"),
        ("30", True, "23.40"),
    ],
)
def test_fiaip_reads_the_whole_mission(
    hours: str, over_month: bool, daily: str
) -> None:
    """13 or 26 by the hours of the mission, 10% less past a month."""
    paid = _daily(
        "agenti-immobiliari-fiaip",
        hours_away=None,
        mission_hours=Decimal(hours),
        mission_over_month=over_month,
    )
    assert paid == Decimal(daily)
