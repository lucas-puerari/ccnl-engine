"""The hours of a month, and what the TFR counts of an hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.absence.insured.weather.rules import hour_pay, month_hours
from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.hourly.models import HourlyPercentage
from ccnl_engine.compensation.models import Allowance


@pytest.mark.parametrize(
    ("day", "weekly", "week_days", "whole", "hours"),
    [
        (date(2026, 3, 27), 40, 5, True, 176),
        (date(2026, 1, 31), 40, 5, True, 176),
        (date(2026, 3, 1), 40, 5, False, "173.3333"),
        (date(2026, 3, 1), 39, 6, True, 169),
    ],
    ids=["march", "january-with-its-holidays", "part-of-march", "six-days"],
)
def test_the_hours_that_can_be_worked_in_a_month(
    day: date, weekly: int, week_days: int, hours: int | str, *, whole: bool
) -> None:
    """22 weekdays in March and January 2026, 26 days but Sundays in March."""
    found = month_hours(day, Decimal(weekly), week_days, whole=whole)
    assert found.quantize(Decimal("0.0001")) == Decimal(hours)


def _allowance(code: str, **fields: object) -> Allowance:
    zero = {
        "periods": [{"valid_from": "2025-01-01", "valid_until": None, "value": "0"}]
    }
    return Allowance.model_validate(
        {"code": code, "description": code, "monthly": zero} | fields
    )


def test_a_percentage_out_of_the_tfr_stays_out_of_its_hour() -> None:
    """10 an hour and 20% of it, which the TFR does not count: 12 and 10."""
    rate = {
        "periods": [{"valid_from": "2025-01-01", "valid_until": None, "value": "0.20"}]
    }
    percentage = HourlyPercentage.model_validate({
        "code": "THIRD",
        "description": "terzo elemento",
        "rate": rate,
        "settlement": "cash",
        "tfr_relevant": False,
        "provenance": {"status": "derived", "transformation": "a synthetic clause"},
    })
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
    day = date(2026, 3, 27)
    assert hour_pay(chain, (percentage,), Decimal(100), day) == Decimal(12)
    assert hour_pay(chain, (percentage,), Decimal(100), day, in_tfr=True) == 10


def test_the_hour_holds_the_cash_and_the_tfr_less_of_it() -> None:
    """(1,000 + 50 + 30 + 20) / 100 + 0.50: 11.50; 11.30 without the 20."""
    rate = TimeSeries.model_validate({
        "periods": [{"valid_from": "2025-01-01", "valid_until": None, "value": "0.50"}]
    })
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(50),
        allowances=(
            (_allowance("KEPT"), Decimal(30)),
            (_allowance("OUT", tfr_relevant=False), Decimal(20)),
            (_allowance("BOARD", in_kind=True), Decimal(70)),
            (_allowance("ITS", hourly=rate), Decimal(0)),
        ),
    )
    day = date(2026, 3, 27)
    assert hour_pay(chain, (), Decimal(100), day) == Decimal("11.50")
    assert hour_pay(chain, (), Decimal(100), day, in_tfr=True) == Decimal("11.30")
