"""Relative absorption of individual pay against a reference level."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.step.rules import (
    _relative_steps,
    paid_step_increase,
    relative_reduction,
)
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
    SeniorityPromotion,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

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


@pytest.mark.parametrize(
    ("count", "relative", "whole"),
    [
        (None, "53.76", "109.61"),
        (0, "0", "0"),
        (7, "0", "0"),
    ],
)
def test_absorption_uses_only_steps_paid_by_the_selected_clock(
    count: int | None,
    relative: str,
    whole: str,
) -> None:
    """The restart matures in March, but stated awards use their own clock and cap."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    hired = date(2020, 1, 1)
    feb, mar = date(2026, 2, 1), date(2026, 3, 1)
    fact = SeniorityFact(
        73,
        feb,
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
    )
    if count is not None:
        fact = replace(fact, earned=EarnedIncrements(count, Decimal("109.61") * count))
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            seniority=fact,
            employment_period=EmploymentPeriod(hired),
            contract_type=Permanent(),
            pension_fund=None,
            roles=frozenset(),
        ),
    )
    assert _relative_steps(ccnl, clause, fact, feb, mar, request=request) == Decimal(
        relative
    )
    assert paid_step_increase(
        ccnl, "QD3", fact, feb, mar, request=request, category=None
    ) == Decimal(whole)
    assert (
        paid_step_increase(ccnl, "QD3", fact, mar, mar, request=request, category=None)
        == 0
    )


@pytest.mark.parametrize(("count", "whole"), [(6, "109.61"), (7, "0")])
def test_stated_award_respects_the_cap_when_service_matures_a_step(
    count: int, whole: str
) -> None:
    """The regular service clock matures in March, but cannot pay an eighth step."""
    ccnl = load_ccnl("bancari-abi")
    feb, mar = date(2026, 2, 1), date(2026, 3, 1)
    fact = SeniorityFact(
        47,
        feb,
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(count, Decimal("109.61") * count),
    )
    assert paid_step_increase(
        ccnl, "QD3", fact, feb, mar, request=None, category=None
    ) == Decimal(whole)


def test_a_renewal_cannot_revalue_an_already_absorbed_step() -> None:
    """The first step was paid at 49.54, even though its rate is now 60."""
    ccnl = load_ccnl("bancari-abi")
    feb, mar, apr = (date(2026, m, 1) for m in (2, 3, 4))
    series = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=feb, valid_until=apr, value=Decimal("49.54")),
            ValidityPeriod(valid_from=apr, valid_until=None, value=Decimal(60)),
        )
    )
    rules = ccnl.parameters.seniority_increments.model_copy(
        update={
            "amount_by_level": {"3A4": series},
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "seniority_increments": rules,
                }
            )
        }
    )
    fact = SeniorityFact(48, mar, SenioritySource.PAYSLIP)
    assert paid_step_increase(
        ccnl, "3A4", fact, feb, apr, request=None, category=None
    ) == Decimal("49.54")
