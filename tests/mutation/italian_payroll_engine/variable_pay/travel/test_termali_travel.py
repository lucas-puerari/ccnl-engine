"""The hours of travel in two spans and the transfers in months of pay.

Terme level 5 of a new hire, March 2026: 1,464.11 a month, an hour 8.446951.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.compensation.test_termali_pay_items_text import (  # noqa: E501
    _run,
    _worker,
)

_DAY = date(2026, 3, 10)


def _item(event: TravelAllowanceEvent) -> TravelAllowanceItem:
    (item,) = (
        i
        for i in _run(_worker(), event).pay_items
        if isinstance(i, TravelAllowanceItem)
    )
    return item


def _trip(hours: str, at_work: str | None, days: int = 1) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        _DAY,
        days,
        True,
        "none",
        travel_hours=Decimal(hours),
        travel_hours_at_work=None if at_work is None else Decimal(at_work),
    )


@pytest.mark.parametrize(
    ("hours", "at_work", "days", "amount"),
    [
        ("5", "0", 1, "42.23"),
        ("9", "0", 1, "71.80"),
        ("5", "6", 1, "29.56"),
        ("5", "8", 1, "21.12"),
        ("5", "10", 1, "21.12"),
        ("5", "6", 3, "88.68"),
    ],
    ids=["whole", "past", "span-left", "span-used", "span-passed", "three-days"],
)
def test_the_two_spans(hours: str, at_work: str, days: int, amount: str) -> None:
    """The spans are of a day: three equal days are three times one."""
    item = _item(_trip(hours, at_work, days))

    assert (item.amount, item.taxable_amount) == (Decimal(amount), Decimal(amount))
    assert item.exempt_amount == Decimal(0)


def test_the_hours_at_work_are_a_fact() -> None:
    """The error names the field and the value for none."""
    with pytest.raises(MissingRuleError) as raised:
        _run(_worker(), _trip("5", None))

    assert "TravelAllowanceEvent.travel_hours_at_work, 0 for none" in str(raised.value)
    assert raised.value.feature == "travel_allowance"
    assert raised.value.as_of == _DAY


@pytest.mark.parametrize("lodging", ["one", "both"])
def test_a_stated_amount_wins_on_the_months(lodging: str) -> None:
    """300.00 for each of two days, the family included in the diaria."""
    event = TravelAllowanceEvent(
        _DAY,
        2,
        True,
        lodging,  # type: ignore[arg-type]
        daily_amount=Decimal(300),
        relocation=True,
    )

    assert _item(event).amount == Decimal(600)


@pytest.mark.parametrize(
    ("lodging", "amount"), [("none", "1464.11"), ("one", "732.06"), ("both", "732.06")]
)
def test_the_months_with_a_family(lodging: str, amount: str) -> None:
    """A lodging of the employer halves them, whatever the days."""
    event = TravelAllowanceEvent(
        _DAY,
        5,
        True,
        lodging,  # type: ignore[arg-type]
        relocation=True,
        dependent_children=2,
    )
    item = _item(event)

    assert (item.amount, item.quantity) == (Decimal(amount), Decimal(1))


def test_the_increments_are_in_the_month_of_a_transfer() -> None:
    """Half of the pay of a worker with increments, not of the minimo."""
    since = SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    worker = replace(_worker(), seniority=since)
    event = TravelAllowanceEvent(_DAY, 1, True, "none", relocation=True)
    result = _run(worker, event)
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))

    assert item.amount > Decimal(740)
    assert abs(item.amount - (result.period_gross - item.amount) / 2) <= Decimal("0.01")
