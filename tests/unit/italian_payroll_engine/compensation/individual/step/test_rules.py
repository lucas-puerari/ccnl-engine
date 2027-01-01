"""Relative absorption of individual pay against a reference level."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.step.rules import (
    _relative_steps,
    relative_reduction,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )

_RULES = "italian_payroll_engine.compensation.individual.step.rules."


@pytest.mark.parametrize(
    ("month", "months", "expected"),
    [(2, None, "0"), (3, None, "2.07"), (3, 0, "2.07"), (3, 48, "55.83")],
)
def test_relative_reduction_uses_minimum_and_bare_step_differences(
    month: int, months: int | None, expected: str
) -> None:
    """The level minima differ by EUR 2.07 more and a new bare step by 53.76."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    day = date(2026, month, 1)
    fact = (
        None if months is None else SeniorityFact(months, day, SenioritySource.PAYSLIP)
    )
    assert relative_reduction(ccnl, clause, fact, date(2026, 2, 1), day) == Decimal(
        expected
    )


def test_an_unchanged_difference_absorbs_nothing() -> None:
    """Between two months of the same table the minima differ by as much."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    march, april = date(2026, 3, 1), date(2026, 4, 1)
    assert relative_reduction(ccnl, clause, None, march, april) == 0


@pytest.mark.parametrize(
    ("months", "on", "adjustment", "counted"),
    [
        # 48 months reached on 2 March: 47 on the first of it, 46 in February.
        (48, date(2026, 3, 2), None, [46, 47]),
        (48, date(2026, 3, 2), -6, [40, 41]),
        (48, date(2026, 3, 2), 3, [49, 50]),
        # The service recognised starts on 20 March, and never falls under 0.
        (0, date(2026, 3, 20), None, [0, 0]),
        (1, date(2026, 3, 1), -6, [0, 0]),
    ],
    ids=["first-of-month", "delayed", "advanced", "not-started", "never-negative"],
)
def test_the_steps_count_the_service_at_the_first_of_each_month(
    monkeypatch: pytest.MonkeyPatch,
    months: int,
    on: date,
    adjustment: int | None,
    counted: list[int],
) -> None:
    """Three steps held before and five after are two new ones, 10 euro each."""
    asked: list[tuple[object, ...]] = []
    steps = iter((3, 5))

    def count(*args: object) -> int:
        asked.append(args)
        return next(steps)

    monkeypatch.setattr(_RULES + "_resolve_seniority_count", count)
    ccnl = SimpleNamespace(parameters=SimpleNamespace(seniority_increments="table"))
    rule = SimpleNamespace(level="QD3", bare_step_difference=Decimal(10))
    fact = SeniorityFact(
        months, on, SenioritySource.PAYSLIP, step_months_adjustment=adjustment
    )
    value = _relative_steps(
        cast("CCNL", ccnl),
        cast("RelativeAbsorption", rule),
        fact,
        date(2026, 2, 15),
        date(2026, 3, 31),
    )
    assert value == Decimal(20)
    assert asked == [("table", "QD3", None, service) for service in counted]
