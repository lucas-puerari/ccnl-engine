"""The days of CISOA and their amounts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.weather.farm.models import FarmStopRules
from italian_payroll_engine.absence.insured.weather.farm.rules import (
    contractual_wage,
    day_share,
    days_possible_before,
    farm_pay,
    paid_by_inps,
)
from italian_payroll_engine.absence.insured.weather.inputs import (
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.sickness.term.rules import DailyQuota

D = Decimal
_GUARANTEE = load_insured_absence_rates().wage_guarantee
_RULES = FarmStopRules.model_validate({
    "top_up": "0.10",
    "divisor": "26",
    "provenance": {"status": "missing"},
})


@pytest.mark.parametrize(
    ("day", "other", "paid"),
    [
        (date(2026, 6, 30), False, False),
        (date(2026, 7, 1), False, True),
        (date(2026, 12, 31), False, True),
        (date(2027, 1, 1), False, False),
        (date(2026, 7, 1), True, False),
    ],
    ids=["eve", "first", "last", "after", "other-cause"],
)
def test_the_days_inps_pays_itself(day: date, *, other: bool, paid: bool) -> None:
    """From 1 July to 31 December 2026, for the weather."""
    event = WeatherStopEvent((WeatherStopDay(day, D(8)),), other_cause=other)
    assert paid_by_inps(event, _GUARANTEE.farm) is paid


@pytest.mark.parametrize(
    ("hours", "share"),
    [("6.5", "1"), ("8", "1"), ("6.4", "0.5"), ("3.25", "0.5"), ("3.24", "0")],
)
def test_the_share_of_a_day(hours: str, share: str) -> None:
    """A day of 6.5 hours: whole, half, or not enough."""
    assert day_share(D(hours), D("6.5")) == D(share)


@pytest.mark.parametrize(
    ("first", "hired", "days"),
    [
        (date(2026, 1, 1), None, 0),
        (date(2026, 1, 5), None, 3),
        (date(2026, 1, 5), date(2020, 1, 1), 3),
        (date(2026, 1, 12), date(2026, 1, 5), 6),
        (date(2026, 1, 12), date(2026, 1, 20), 0),
    ],
    ids=["new-year", "one-week", "hired-before", "hired-in-year", "hired-later"],
)
def test_the_days_possible_before(first: date, hired: date | None, days: int) -> None:
    """The days but Sundays: 4 January 2026 is one."""
    assert days_possible_before(first, hired) == days


def _allowance(code: str, *, territorial: bool) -> Allowance:
    zero = {
        "periods": [{"valid_from": "2025-01-01", "valid_until": None, "value": "0"}]
    }
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": zero,
        "territorial": territorial,
    })


_CHAIN = MonthlyPayChain(
    base=D(1300),
    seniority=D(26),
    allowances=(
        (_allowance("PROVINCE", territorial=True), D(260)),
        (_allowance("OWN", territorial=False), D(13)),
    ),
)


def test_the_contractual_wage() -> None:
    """The minimo, the increments and the province: not what the firm pays."""
    assert contractual_wage(_CHAIN) == 1586


def _month(months: str) -> MonthPay:
    quota = DailyQuota(DailyDivisorMethod.BY_26, D(26))
    return MonthPay(_CHAIN, quota, D(months), D("0.0884"))


def test_the_amounts_of_two_days() -> None:
    """1,599 / 26 x 2 = 123; x 14/12 x 80% x 94.16% = 108.10; 10% of 120 = 12."""
    pay = farm_pay(D(2), _month("2"), D(1560), _RULES, _GUARANTEE)
    assert (pay.days, pay.deduction, pay.contractual) == (D(2), D(123), D(120))
    assert (pay.advance, pay.top_up) == (D("108.10"), D(12))


def test_the_advance_on_the_pay_of_the_month_before() -> None:
    """50 x 2 x 14/12 x 80% x 94.16% = 87.88; the rest is of this month."""
    pay = farm_pay(D(2), _month("2"), D(1560), _RULES, _GUARANTEE, D(50))
    assert (pay.deduction, pay.advance, pay.top_up) == (D(123), D("87.88"), D(12))
    hourly = farm_pay(D(2), None, D(1560), _RULES, _GUARANTEE, D(50))
    assert (hourly.deduction, hourly.advance) == (D(0), D(0))


def test_the_days_are_at_most_the_divisor() -> None:
    """27 working days take off the month and no more."""
    pay = farm_pay(D(27), _month("0"), D(1560), _RULES, _GUARANTEE)
    assert (pay.days, pay.deduction, pay.top_up) == (D(26), D(1599), D(156))
    assert pay.advance == D("1204.49")


def test_a_worker_paid_by_the_hour_loses_no_monthly_pay() -> None:
    """The share of the CCNL alone, of 60 a day."""
    pay = farm_pay(D(1), None, D(1560), _RULES, _GUARANTEE)
    assert (pay.deduction, pay.advance, pay.top_up) == (D(0), D(0), D(6))
