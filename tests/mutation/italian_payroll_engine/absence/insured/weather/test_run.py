"""A day of rain on the payslip of an operaio of level 3, March 2026.

An hour of the wage guarantee is 1,708.44 / 176 = 9.7070, less 5.84%; an hour of
work 14.1296.  Ten hours of stop in two days, three of them on the site on the
long one: 9.7070 x 10 x 0.9416 = 91.40 and (14.1296 - 9.7070) x 3 = 13.27.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

_THIRD = "edilizia-ance 3 operaio"


def test_the_two_lines_and_the_decision_of_a_stop() -> None:
    """The short day has only the integration, its hours on the site or not."""
    event = WeatherStopEvent(
        (
            WeatherStopDay(date(2026, 3, 3), Decimal(8), Decimal(3)),
            WeatherStopDay(date(2026, 3, 4), Decimal(2), Decimal(2)),
        ),
        Decimal(20),
    )
    result = building_payslip(_THIRD, hours=166, events=(event,))
    lines = {
        item.kind: item.amount
        for item in result.pay_items
        if item.kind in {"maternity_item", "absence_integration_item"}
    }
    assert lines == {
        "maternity_item": Decimal("91.40"),
        "absence_integration_item": Decimal("13.27"),
    }
    (decision,) = [d for d in result.decisions if d.capability == "weather_stop"]
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule.endswith("work_rules.insured_absence.weather_stop")
    assert decision.amount == Decimal("104.67")
    assert decision.inputs == {
        "hours": Decimal(10),
        "pending_hours": Decimal(20),
        "advanced_hours": Decimal(10),
        "hour_pay": Decimal("14.13"),
        "hour_integration": Decimal("9.71"),
        "advance": Decimal("91.40"),
        "on_site_hours": Decimal(3),
        "employer_difference": Decimal("13.27"),
    }


def test_a_month_of_stops_has_no_minimum() -> None:
    """INPS pays a benefit in it: no question of the days of a base of 26."""
    days = tuple(
        WeatherStopDay(date(2026, 3, n), Decimal(8), Decimal(0)) for n in range(9, 14)
    )
    event = WeatherStopEvent(days, Decimal(0))
    codes = [
        {i.code for i in building_payslip(_THIRD, hours=40, events=events).issues}
        for events in ((), (event,))
    ]
    assert ["inps_minimum_base_undetermined" in found for found in codes] == [
        True,
        False,
    ]
