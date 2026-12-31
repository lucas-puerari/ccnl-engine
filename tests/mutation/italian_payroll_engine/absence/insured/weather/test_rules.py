"""The hours of a month, and what the TFR counts of an hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.weather.rules import (
    month_hours,
    stop_pay,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.base.rules import hour_pay
from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent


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
        "provenance": {"status": "missing"},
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


@pytest.mark.parametrize(
    ("limit", "pending", "advanced"),
    [(None, 0, 24), (None, 500, 24), (150, 140, 10), (150, 150, 0), (150, 170, 0)],
)
def test_the_hours_the_employer_advances(
    limit: int | None, pending: int, advanced: int
) -> None:
    """All of them under a CCNL that sets no limit."""
    base = load_ccnl("edilizia-ance").work_rules
    assert base is not None
    assert base.insured_absence is not None
    found = base.insured_absence.weather_stop
    assert found is not None
    rules = found.model_copy(
        update={"advanced_hours": None if limit is None else Decimal(limit)}
    )
    days = tuple(
        WeatherStopDay(date(2026, 3, n), Decimal(8), Decimal(0)) for n in (3, 4, 5)
    )
    event = WeatherStopEvent(days, Decimal(pending))
    pay = stop_pay(event, rules, Decimal(14), Decimal(10), Decimal("0.0584"))
    assert pay.advanced_hours == advanced
    assert pay.advance == (Decimal("9.416") * advanced).quantize(Decimal("0.01"))
