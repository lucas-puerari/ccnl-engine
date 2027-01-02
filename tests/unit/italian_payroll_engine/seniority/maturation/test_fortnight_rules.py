"""Boundary cases for a step payable from the second fortnight."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.models import (
    ChainSeniority,
    ChainWorker,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.fortnight.rules import (
    fortnight_discount,
    half_month_seniority,
)
from italian_payroll_engine.seniority.maturation.rules import step_service_date
from italian_payroll_engine.seniority.models import (
    SeniorityIncrements,
    StepStart,
    StepTiming,
)

_PAY = date(2026, 3, 27)
_RULES = SeniorityIncrements(
    cadence_months=24,
    maximum_count=2,
    step_start=StepStart(default="half_month"),
    amount_by_level={
        "1": TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2020, 1, 1),
                    valid_until=None,
                    value=Decimal("53.20"),
                ),
            )
        )
    },
)


@pytest.mark.parametrize(
    ("ended", "cutoff"),
    [
        (None, date(2026, 3, 15)),
        (date(2026, 3, 15), date(2026, 2, 28)),
        (date(2026, 3, 16), date(2026, 3, 15)),
    ],
)
def test_second_fortnight_requires_employment_on_the_sixteenth(
    ended: date | None,
    cutoff: date,
) -> None:
    """The cutoff switches from last month to this month's fifteenth."""
    assert step_service_date(_PAY, "half_month", ended) == cutoff


@pytest.mark.parametrize(
    ("year", "day", "clock", "rate", "discount"),
    [
        (2024, 1, 24, "53.20", "26.60"),
        (2024, 15, 24, "53.21", "26.60"),
        (2024, 16, 23, "53.20", "0"),
        (2022, 15, 48, "53.20", "26.60"),
        (2020, 15, 72, "53.20", "0"),
    ],
)
def test_only_a_new_step_is_halved(
    year: int,
    day: int,
    clock: int,
    rate: str,
    discount: str,
) -> None:
    """Preexisting and capped steps are not prorated."""
    fact = SeniorityFact.since(date(year, 3, day), SenioritySource.EMPLOYER_RECORDS)
    assert fortnight_discount(_RULES, "1", fact, clock, _PAY, Decimal(rate)) == Decimal(
        discount
    )


@pytest.mark.parametrize(
    ("timing", "has_fact", "clock", "full", "expected"),
    [
        ("half_month", True, 48, "106.40", "79.80"),
        ("half_month", True, 47, "53.20", "53.20"),
        ("half_month", True, 24, "0", "0"),
        ("half_month", True, None, "106.40", "106.40"),
        ("half_month", False, 48, "106.40", "106.40"),
        ("next_month", True, 48, "106.40", "106.40"),
    ],
)
def test_fortnight_prices_only_an_eligible_new_step(
    timing: StepTiming,
    has_fact: bool,
    clock: int | None,
    full: str,
    expected: str,
) -> None:
    """Only data opting in with a complete clock can prorate a step."""
    rules = _RULES.model_copy(update={"step_start": StepStart(default=timing)})
    hired = date(2022, 3, 15)
    fact = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    service = ChainSeniority(
        months=47,
        increment_months=clock,
        level_started_on=None,
        career_months=None,
        fact=fact if has_fact else None,
    )
    worker = ChainWorker(
        category=None,
        roles=frozenset(),
        hired_on=hired,
        weekly_hours=None,
        full_time_weekly_hours=None,
    )
    assert half_month_seniority(
        rules, "1", service, worker, _PAY, Decimal(full)
    ) == Decimal(expected)
