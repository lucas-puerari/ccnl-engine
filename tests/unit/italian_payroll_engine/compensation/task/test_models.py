"""The units counted and the amount of a task."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.task.models import (
    TaskAllowance,
    TaskAllowances,
    TaskPrice,
)

_A = frozenset({"A"})


def _task(**changes: object) -> TaskAllowance:
    values: dict[str, object] = {
        "code": "rooms",
        "description": "rooms",
        "prices": (TaskPrice(levels=_A, each=Decimal(2)),),
    }
    return TaskAllowance.model_validate(values | changes)


@pytest.mark.parametrize(
    ("units", "count"),
    [("0", 0), ("50", 0), ("55", 0), ("56", 1), ("60", 1), ("65", 1), ("66", 2)],
)
def test_a_fraction_counts_above_half_a_step(units: str, count: int) -> None:
    """Ten rooms a step beyond fifty, a fraction above five."""
    task = _task(free=Decimal(50), step=Decimal(10))

    assert task.count(Decimal(units)) == count


@pytest.mark.parametrize(
    ("units", "count"), [("300", 0), ("301", 6), ("325", 6), ("326", 7), ("400", 8)]
)
def test_a_task_paid_from_a_size_counts_every_unit(units: str, count: int) -> None:
    """Fifty square metres a step, all of them once above 300."""
    task = _task(above=Decimal(300), step=Decimal(50))

    assert task.count(Decimal(units)) == count


def test_a_divisible_task_counts_its_units_as_they_are() -> None:
    """The euros collected, beyond the free ones."""
    assert _task(divisible=True).count(Decimal("12.5")) == Decimal("12.5")
    free = _task(divisible=True, free=Decimal(10))
    assert free.count(Decimal("12.5")) == Decimal("2.5")
    assert free.count(Decimal(3)) == Decimal(0)


@pytest.mark.parametrize(
    ("count", "amount"), [(0, "0"), (1, "3"), (2, "5"), (3, "5.5"), (5, "6.5")]
)
def test_the_units_beyond_the_table_pay_their_own_price(
    count: int, amount: str
) -> None:
    """3 for one, 5 for two, half a euro for each further one."""
    price = TaskPrice(levels=_A, each=Decimal("0.5"), totals=(Decimal(3), Decimal(5)))

    assert price.amount(Decimal(count)) == Decimal(amount)


def test_a_price_is_of_its_levels() -> None:
    """A level without a price has none; two prices of one level are refused."""
    task = _task()

    assert task.price("A") is task.prices[0]
    assert task.price("B") is None
    with pytest.raises(ValidationError, match="task rooms: a level has two prices"):
        _task(prices=(TaskPrice(levels=_A), TaskPrice(levels=_A)))


def test_the_codes_of_a_ccnl_are_distinct() -> None:
    """Two tasks of one code are refused."""
    known = load_ccnl("portieri-fabbricati-confedilizia").parameters.task_allowances
    assert known is not None

    with pytest.raises(ValidationError, match="the codes of the tasks must be"):
        TaskAllowances(
            valid_from=date(2026, 1, 1),
            tasks=(_task(), _task()),
            provenance=known.provenance,
        )


def test_a_task_is_whole_continuous_and_reduced_by_default() -> None:
    """What a task is when the data say nothing."""
    task = _task()

    assert (task.free, task.above, task.step) == (Decimal(0), Decimal(0), Decimal(1))
    assert (task.maximum, task.group) == (None, None)
    assert not task.divisible
    assert not task.full_time_default
    assert task.extra_months
    assert task.part_time_proportionable
    assert task.absence_relevant
