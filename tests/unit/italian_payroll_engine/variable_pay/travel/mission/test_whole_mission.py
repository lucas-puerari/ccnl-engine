"""Forze di polizia: the bands pay the whole mission, not each of its dates.

D.P.R. 57/2022 art. 9 gives 24.00 euro for 24 hours and D.P.R. 359/1996 art.
6 pays 40% of it from eight hours: 0.40 an hour, 9.60 for a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import band_daily_amount

_RULES = present(
    present(load_ccnl("forze-polizia-ordinamento-civile").work_rules).travel_allowance
)
_TERMS = TravelTerms(_RULES, "x")


def _mission(hours: str, days: int, *, habitual: bool = False) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 3, 10),
        days,
        True,
        "none",
        mission_hours=Decimal(hours),
        habitual_travel=habitual,
    )


@pytest.mark.parametrize(
    ("hours", "days", "daily"),
    [("3.5", 2, "0"), ("7", 2, "3.50"), ("20", 2, "4.00"), ("30", 1, "12.00")],
)
def test_the_mission_is_paid_once_over_its_dates(
    hours: str, days: int, daily: str
) -> None:
    """Seven hours are 7.00, twenty 8.00 and thirty 12.00, whatever the dates."""
    assert band_daily_amount(_mission(hours, days), _RULES, _TERMS) == Decimal(daily)


def test_without_the_hours_of_a_day_each_date_has_the_band() -> None:
    """The other agreements: twenty hours pay the band for each of two days."""
    daily = _RULES.model_copy(update={"mission_day_hours": None})

    assert band_daily_amount(_mission("20", 2), daily, _TERMS) == Decimal("8.00")


def test_a_discount_lowers_the_mission_before_it_is_divided() -> None:
    """Half of the 9.60 of a day is 4.80; thirty hours of it are 6.00."""
    rules = _RULES.model_copy(update={"habitual_discount": Decimal("0.5")})

    mission = _mission("30", 2, habitual=True)
    assert band_daily_amount(mission, rules, _TERMS) == Decimal("3.00")
