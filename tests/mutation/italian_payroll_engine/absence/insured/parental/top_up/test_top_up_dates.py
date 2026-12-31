"""Hand oracles: the rates of a parental top-up that change with the day.

On a daily base of 100 with 30 paid by INPS: 50% leaves 20, 60% leaves 30.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

_PAY = cast("MonthPay", SimpleNamespace(monthly=Decimal(3000)))


def _rule(*steps: tuple[str, str], start: str | None = "2024-01-01") -> ParentalTopUp:
    return ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 90,
        "valid_from": start,
        "later_rates": [{"valid_from": day, "rate": rate} for day, rate in steps],
        "provenance": {"status": "missing"},
    })


@pytest.mark.parametrize(
    ("day", "due"),
    [
        (date(2026, 2, 28), 20),
        (date(2026, 3, 1), 30),
        (date(2026, 12, 31), 30),
        (date(2027, 1, 1), 40),
    ],
)
def test_the_last_rate_in_force_is_due(day: date, due: int) -> None:
    """60% from 1 March 2026, 70% from 1 January 2027."""
    rule = _rule(("2026-03-01", "0.6"), ("2027-01-01", "0.7"))

    assert rule.due(day, Decimal("0.3"), Decimal(100), _PAY) == due


@pytest.mark.parametrize(
    "steps",
    [
        (("2024-01-01", "0.6"),),
        (("2027-01-01", "0.7"), ("2026-03-01", "0.6")),
        (("2026-03-01", "0.6"), ("2026-03-01", "0.7")),
    ],
    ids=["on-the-first-day", "out-of-order", "twice"],
)
def test_the_later_rates_follow_in_order(steps: tuple[tuple[str, str], ...]) -> None:
    """A step on the first day of the rule, or not after the one before."""
    with pytest.raises(ValidationError, match="later parental rates must follow"):
        _rule(*steps)


def test_a_rule_without_a_first_day_takes_any_step() -> None:
    """The rate of the rule holds before the step."""
    rule = _rule(("2026-03-01", "0.6"), start=None)

    assert rule.rate_on(date(2020, 1, 1)) == Decimal("0.5")


def test_a_step_sets_its_own_cap_and_months() -> None:
    """Ninety days at the standard rate, then 180 at any rate of the law."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 90,
        "valid_from": "2025-07-01",
        "only_standard_rate": True,
        "later_rates": [
            {"valid_from": "2026-01-01", "rate": "0.6"},
            {
                "valid_from": "2027-01-01",
                "rate": "1",
                "max_days": 180,
                "only_standard_rate": False,
            },
        ],
        "provenance": {"status": "missing"},
    })
    standard, enhanced = Decimal("0.3"), Decimal("0.8")
    before, first = date(2025, 6, 30), date(2025, 7, 1)
    middle, last = date(2026, 12, 31), date(2027, 1, 1)

    assert [rule.max_days_on(day) for day in (first, middle, last)] == [90, 90, 180]
    assert [
        rule.covers(day, standard, standard) for day in (before, first, middle, last)
    ] == [False, True, True, True]
    assert [rule.covers(day, enhanced, standard) for day in (first, middle, last)] == [
        False,
        False,
        True,
    ]
    assert not rule.covers(last, None, standard)
